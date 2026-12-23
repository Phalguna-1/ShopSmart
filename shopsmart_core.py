"""Inventory, checkout, analytics, and report functions."""

import csv
import json
import os
from datetime import datetime


def load_data():
    """Load saved files or start with empty lists."""
    products, sales = [], []
    if os.path.exists("inventory.csv"):
        with open("inventory.csv", newline="", encoding="utf-8") as file:
            products = [{**r, "price": float(r["price"]), "quantity": int(r["quantity"])}
                        for r in csv.DictReader(file)]
    if os.path.exists("sales.json"):
        with open("sales.json", encoding="utf-8") as file:
            sales = json.load(file)
    return products, sales


def save_data(products, sales=None):
    """Save inventory and optionally sales."""
    with open("inventory.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, ["id", "name", "category", "price", "quantity"])
        writer.writeheader()
        writer.writerows(products)
    if sales is not None:
        with open("sales.json", "w", encoding="utf-8") as file:
            json.dump(sales, file, indent=2)


def inventory(products, action, product=None, query="", price=None, quantity=None):
    """Add, find, update, list, or group inventory products."""
    if action == "add":
        if not all(product[k] for k in ("id", "name", "category")):
            raise ValueError("ID, name, and category are required.")
        if any(p["id"] == product["id"] for p in products):
            raise ValueError("Product ID already exists.")
        if product["price"] < 0 or product["quantity"] < 0:
            raise ValueError("Price and quantity cannot be negative.")
        products.append(product)
        save_data(products)
        return [product]
    if action == "search":
        return [p for p in products if p["id"] == query or p["name"].lower() == query.lower()]
    if action == "update":
        item = next((p for p in products if p["id"] == query), None)
        if item is None:
            raise ValueError("Product ID not found.")
        if (price is not None and price < 0) or (quantity is not None and quantity < 0):
            raise ValueError("Price and quantity cannot be negative.")
        if price is not None:
            item["price"] = price
        if quantity is not None:
            item["quantity"] = quantity
        save_data(products)
        return [item]
    if action == "low":
        return [p for p in products if p["quantity"] < 10]
    if action == "categories":
        groups = {}
        for item in products:
            groups.setdefault(item["category"], []).append(item)
        return groups
    return products


def checkout(products, sales, customer, phone, cart, discount, tax):
    """Check stock, calculate a bill, update stock, and save the sale."""
    if not customer or not phone or not cart:
        raise ValueError("Customer details and at least one item are required.")
    wanted = {}
    for pid, amount in cart:
        wanted[pid] = wanted.get(pid, 0) + amount
    items, subtotal = [], 0
    for pid, amount in wanted.items():
        product = next((p for p in products if p["id"] == pid), None)
        if product is None or amount <= 0 or amount > product["quantity"]:
            raise ValueError("Product not found or stock insufficient: " + pid)
        total = round(product["price"] * amount, 2)
        items.append({"id": pid, "name": product["name"], "category": product["category"],
                      "quantity": amount, "unit_price": product["price"], "total": total})
        subtotal += total
    if not 0 <= discount <= 100 or not 0 <= tax <= 100:
        raise ValueError("Discount and tax must be between 0 and 100.")
    off = round(subtotal * discount / 100, 2)
    tax_amount = round((subtotal - off) * tax / 100, 2)
    now = datetime.now()
    prefix = "BILL-" + now.strftime("%Y%m%d") + "-"
    number = 1 + sum(s["bill"].startswith(prefix) for s in sales)
    sale = {"bill": prefix + format(number, "04d"), "date": now.strftime("%Y-%m-%d"),
            "customer": customer, "phone": phone, "items": items, "subtotal": subtotal,
            "discount": off, "tax": tax_amount, "final": round(subtotal - off + tax_amount, 2)}
    for item in products:
        item["quantity"] -= wanted.get(item["id"], 0)
    sales.append(sale)
    save_data(products, sales)
    return sale


def analytics(sales):
    """Calculate revenue, top products, and category totals."""
    units, product_revenue, names, groups = {}, {}, {}, {}
    for sale in sales:
        for item in sale["items"]:
            pid, category = item["id"], item["category"]
            names[pid] = item["name"]
            units[pid] = units.get(pid, 0) + item["quantity"]
            product_revenue[pid] = product_revenue.get(pid, 0) + item["total"]
            group = groups.setdefault(category, [0, 0])
            group[0] += item["quantity"]
            group[1] += item["total"]
    top = sorted(units, key=units.get, reverse=True)[:3]
    revenue = sum(s["final"] for s in sales)
    return {"revenue": revenue, "average": revenue / len(sales) if sales else 0,
            "top": [(names[pid], units[pid]) for pid in top],
            "highest": names[max(product_revenue, key=product_revenue.get)] if product_revenue else None,
            "categories": groups}


def daily_report(sales, date):
    """Return one day's transactions and revenue."""
    bills = [s for s in sales if s["date"] == date]
    return bills, sum(s["final"] for s in bills)


def write_report(products, sales):
    """Write the text summary report."""
    stats = analytics(sales)
    with open("shopsmart_report.txt", "w", encoding="utf-8") as file:
        file.write("Products: " + str(len(products)) + "\n")
        file.write("Sales: " + str(len(sales)) + ", revenue: ₹" + format(stats["revenue"], ".2f") + "\n")
        file.write("Low stock: " + ", ".join(p["name"] for p in inventory(products, "low")) + "\n")
        file.write("Bestsellers: " + ", ".join(name for name, _ in stats["top"]) + "\n")
