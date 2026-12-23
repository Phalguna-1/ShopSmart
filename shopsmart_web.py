"""Local Flask web interface for the ShopSmart core backend."""

import os
import secrets
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, send_file, session, url_for

import shopsmart_core as shop


def create_app():
    """Create the web app and load the backend data once at startup."""
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)
    products, sales = shop.load_data()
    app.config["PRODUCTS"] = products
    app.config["SALES"] = sales

    def product_data():
        """Return the product list loaded from the backend."""
        return app.config["PRODUCTS"]

    def sales_data():
        """Return the sales list loaded from the backend."""
        return app.config["SALES"]

    @app.context_processor
    def add_template_helpers():
        """Expose navigation names in the shared page template."""
        return {"navigation": [
            ("dashboard", "⌂", "Analytics"),
            ("products", "▦", "Products"),
            ("sales", "↗", "Sales / Billing"),
            ("reports", "▤", "Reports"),
        ]}

    @app.route("/")
    def dashboard():
        """Display backend analytics, low stock, and inventory."""
        products, sales = product_data(), sales_data()
        stats = shop.analytics(sales)
        low_products = shop.inventory(products, "low")
        return render_template(
            "shopsmart.html",
            view="dashboard",
            active="dashboard",
            title="ShopSmart Dashboard",
            today=datetime.now().strftime("%A, %b %d, %Y"),
            products=shop.inventory(products, "list"),
            low_products=low_products,
            low_ids={product["id"] for product in low_products},
            stats=stats,
        )

    @app.route("/products")
    def products_page():
        """Display products filtered by backend search, category, or stock."""
        products = product_data()
        query = request.args.get("q", "").strip()
        category = request.args.get("category", "").strip()
        low_only = request.args.get("low") == "1"
        groups = shop.inventory(products, "categories")

        if query:
            shown = shop.inventory(products, "search", query=query)
        elif low_only:
            shown = shop.inventory(products, "low")
        elif category in groups:
            shown = groups[category]
        else:
            shown = shop.inventory(products, "list")

        low_ids = {product["id"] for product in shop.inventory(products, "low")}
        return render_template(
            "shopsmart.html",
            view="products",
            active="products",
            title="Product Inventory",
            products=shown,
            categories=list(groups),
            selected_category=category,
            query=query,
            low_only=low_only,
            low_ids=low_ids,
        )

    @app.route("/products/add", methods=["GET", "POST"])
    def add_product():
        """Add a product through the backend inventory function."""
        if request.method == "POST":
            try:
                product = {
                    "id": request.form.get("id", "").strip(),
                    "name": request.form.get("name", "").strip(),
                    "category": request.form.get("category", "").strip(),
                    "price": float(request.form.get("price", "")),
                    "quantity": int(request.form.get("quantity", "")),
                }
                shop.inventory(product_data(), "add", product=product)
                session.pop("report_ready", None)
                flash("Product added.", "success")
                return redirect(url_for("products_page"))
            except (ValueError, OSError) as error:
                flash(str(error), "error")
        return render_template(
            "shopsmart.html", view="add_product", active="products",
            title="Add Product",
        )

    @app.route("/products/<product_id>/update", methods=["GET", "POST"])
    def update_product(product_id):
        """Update price or quantity through the backend inventory function."""
        product = next((p for p in product_data() if p["id"] == product_id), None)
        if product is None:
            flash("Product ID not found.", "error")
            return redirect(url_for("products_page"))
        if request.method == "POST":
            try:
                price_text = request.form.get("price", "").strip()
                quantity_text = request.form.get("quantity", "").strip()
                if not price_text and not quantity_text:
                    raise ValueError("Enter a new price or quantity.")
                shop.inventory(
                    product_data(), "update", query=product_id,
                    price=float(price_text) if price_text else None,
                    quantity=int(quantity_text) if quantity_text else None,
                )
                session.pop("report_ready", None)
                flash("Product updated.", "success")
                return redirect(url_for("products_page"))
            except (ValueError, OSError) as error:
                flash(str(error), "error")
        return render_template(
            "shopsmart.html", view="update_product", active="products",
            title="Update Product", product=product,
        )

    @app.route("/sales", methods=["GET"])
    def sales_page():
        """Show checkout inputs and the browser session's unprocessed cart."""
        products = product_data()
        cart = session.get("cart", [])
        cart_items = []
        for product_id, quantity in cart:
            product = next((p for p in products if p["id"] == product_id), None)
            cart_items.append({
                "id": product_id,
                "name": product["name"] if product else product_id,
                "quantity": quantity,
            })
        return render_template(
            "shopsmart.html",
            view="sales",
            active="sales",
            title="Sales / Billing",
            products=shop.inventory(products, "list"),
            cart_items=cart_items,
        )

    @app.route("/sales/cart", methods=["POST"])
    def add_to_cart():
        """Add a product ID and quantity to the pending checkout cart."""
        product_id = request.form.get("product_id", "").strip()
        try:
            quantity = int(request.form.get("quantity", ""))
            if not product_id or quantity <= 0:
                raise ValueError("Choose a product and enter a positive quantity.")
            cart = session.get("cart", [])
            cart.append([product_id, quantity])
            session["cart"] = cart
            flash("Item added. Stock will be checked at checkout.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("sales_page"))

    @app.route("/sales/checkout", methods=["POST"])
    def checkout():
        """Complete a sale using the backend checkout function."""
        try:
            sale = shop.checkout(
                product_data(),
                sales_data(),
                request.form.get("customer", "").strip(),
                request.form.get("phone", "").strip(),
                [tuple(item) for item in session.get("cart", [])],
                float(request.form.get("discount", "0") or 0),
                float(request.form.get("tax", "0") or 0),
            )
            session.pop("cart", None)
            session.pop("report_ready", None)
            flash(
                "Bill " + sale["bill"] + " completed · Final bill: ₹"
                + format(sale["final"], ".2f"),
                "success",
            )
        except (ValueError, OSError) as error:
            flash(str(error), "error")
        return redirect(url_for("sales_page"))

    @app.route("/reports")
    def reports_page():
        """Display daily transactions returned by the backend report."""
        report_date = request.args.get(
            "date", datetime.now().strftime("%Y-%m-%d")
        ).strip()
        bills, revenue = [], 0
        try:
            if datetime.strptime(report_date, "%Y-%m-%d").strftime("%Y-%m-%d") != report_date:
                raise ValueError("Use the date format YYYY-MM-DD.")
            bills, revenue = shop.daily_report(sales_data(), report_date)
        except ValueError as error:
            flash(str(error), "error")
        return render_template(
            "shopsmart.html",
            view="reports",
            active="reports",
            title="Reports",
            report_date=report_date,
            bills=bills,
            revenue=revenue,
            report_ready=session.get("report_ready", False),
        )

    @app.route("/reports/summary", methods=["POST"])
    def summary_report():
        """Generate the text summary through the backend report function."""
        session.pop("report_ready", None)
        try:
            shop.write_report(product_data(), sales_data())
            session["report_ready"] = True
            flash("Summary saved to shopsmart_report.txt.", "success")
        except (OSError, ValueError) as error:
            flash(str(error), "error")
        return redirect(url_for("reports_page"))

    @app.route("/reports/download")
    def download_summary():
        """Send the backend-generated text summary as a browser download."""
        if not session.get("report_ready"):
            flash("Generate the summary report before downloading it.", "error")
            return redirect(url_for("reports_page"))
        try:
            return send_file(
                os.path.abspath("shopsmart_report.txt"),
                as_attachment=True,
                download_name="shopsmart_report.txt",
                mimetype="text/plain",
            )
        except OSError as error:
            session.pop("report_ready", None)
            flash("Could not download the report: " + str(error), "error")
            return redirect(url_for("reports_page"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
