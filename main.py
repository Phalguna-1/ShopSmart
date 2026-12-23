"""Simple command-line menus for ShopSmart."""

from datetime import datetime
import shopsmart_core as shop


def show(products):
    """Print products in a small table."""
    print(f'{"ID":10} {"Name":20} {"Category":15} {"Price":>8} Qty')
    for p in products:
        print(f'{p["id"]:10} {p["name"]:20} {p["category"]:15} ₹{p["price"]:7.2f} {p["quantity"]}')
    if not products:
        print("No products found.")


def inventory(products):
    """Run one inventory action."""
    print("1 Add  2 List  3 Search  4 Update  5 Low stock  6 Categories")
    choice = input("Inventory: ").strip()
    try:
        if choice == "1":
            p = {"id": input("ID: ").strip(), "name": input("Name: ").strip(),
                 "category": input("Category: ").strip(), "price": float(input("Price: ")),
                 "quantity": int(input("Quantity: "))}
            shop.inventory(products, "add", p)
        elif choice == "2":
            show(products)
        elif choice == "3":
            show(shop.inventory(products, "search", query=input("ID or exact name: ").strip()))
        elif choice == "4":
            pid = input("Product ID: ").strip()
            price, qty = input("New price (blank to skip): "), input("New quantity (blank to skip): ")
            shop.inventory(products, "update", query=pid, price=float(price) if price else None,
                           quantity=int(qty) if qty else None)
        elif choice == "5":
            show(shop.inventory(products, "low"))
        elif choice == "6":
            for name, items in shop.inventory(products, "categories").items():
                print("\n" + name)
                show(items)
        else:
            print("Choose a listed inventory number.")
    except (ValueError, OSError) as error:
        print("Inventory error:", error)


def sale(products, sales):
    """Take a cart, check out, and print a receipt."""
    name, phone, cart = input("Customer name: ").strip(), input("Phone: ").strip(), []
    show(products)
    while True:
        pid = input("Product ID (blank to checkout): ").strip()
        if not pid:
            break
        try:
            cart.append((pid, int(input("Quantity: "))))
        except ValueError:
            print("Enter a whole number.")
    try:
        bill = shop.checkout(products, sales, name, phone, cart,
                             float(input("Discount % (blank for 0): ") or 0),
                             float(input("Tax % (blank for 0): ") or 0))
        print("\nReceipt:", bill["bill"], bill["date"], "|", name, phone)
        for item in bill["items"]:
            print(item["name"], "x", item["quantity"], "₹" + format(item["total"], ".2f"))
        print("Subtotal ₹", bill["subtotal"], " Discount ₹", bill["discount"],
              " Tax ₹", bill["tax"], " FINAL ₹", bill["final"])
    except (ValueError, OSError) as error:
        print("Sale error:", error)


def reports(products, sales):
    """Show a daily report or save a text summary."""
    date = input("Date YYYY-MM-DD (blank for today): ").strip()
    date = date or datetime.now().strftime("%Y-%m-%d")
    try:
        datetime.strptime(date, "%Y-%m-%d")
        bills, revenue = shop.daily_report(sales, date)
        print("Bills:", len(bills), "Revenue: ₹", format(revenue, ".2f"))
        for bill in bills:
            print(bill["bill"], bill["customer"], "₹" + format(bill["final"], ".2f"))
        if input("Save text summary too? (y/n): ").lower() == "y":
            shop.write_report(products, sales)
            print("Saved shopsmart_report.txt")
    except (ValueError, OSError) as error:
        print("Report error:", error)


def main():
    """Load data and run the main menu."""
    try:
        products, sales = shop.load_data()
    except (ValueError, OSError) as error:
        print("Could not load data:", error)
        return
    while True:
        print("\nA Inventory  B Sales  C Analytics  D Reports  X Exit")
        choice = input("Choose: ").strip().upper()
        if choice == "A":
            inventory(products)
        elif choice == "B":
            sale(products, sales)
        elif choice == "C":
            stats = shop.analytics(sales)
            print("Revenue: ₹", format(stats["revenue"], ".2f"), "Average bill: ₹", format(stats["average"], ".2f"))
            print("Top products (name, units):", stats["top"], "Highest revenue product:", stats["highest"])
            print("Category sales:", stats["categories"], "\nLow stock:")
            show(shop.inventory(products, "low"))
        elif choice == "D":
            reports(products, sales)
        elif choice == "X":
            break
        else:
            print("Choose A, B, C, D, or X.")


if __name__ == "__main__":
    main()
