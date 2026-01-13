import os
import time
import random

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


class Item:
    def __init__(self, code, name, price, stock=None):
        self.code = code
        self.name = name
        self.price = price
        self.stock = stock if stock is not None else random.randint(0, 10)


class VendingMachine:
    def __init__(self):
        self.categories = {}  # { name: {code, items[]} }

    # ---------------- DISPLAY ----------------
    def display_menu(self):
        clear_screen()
        print("====== VENDING MACHINE ======\n")

        for cat_name, cat_data in self.categories.items():
            print(f"[{cat_data['code']}] {cat_name}")
            for item in cat_data["items"]:
                stock = "(OUT OF STOCK)" if item.stock == 0 else f"(STOCK: {item.stock})"
                print(f"\t[{item.code}] {item.name} - AED {item.price:.2f} {stock}")
            print()

        print("Enter Item Code:")

    # ---------------- CATEGORY & ITEM MGMT ----------------
    def add_category(self, name):
        if name in self.categories:
            raise ValueError("Category already exists.")
        code = f"{len(self.categories) + 1:02}"
        self.categories[name] = {"code": code, "items": []}

    def get_category_by_code(self, code):
        for name, data in self.categories.items():
            if data["code"] == code:
                return name
        return None

    def generate_item_code(self, category_name):
        base = self.categories[category_name]["code"]
        used = {int(item.code[2:]) for item in self.categories[category_name]["items"]}
        for i in range(1, 100):
            if i not in used:
                return f"{base}{i:02}"
        raise RuntimeError("Item limit reached.")

    def add_or_increment_item(self, category_code, name):
        category = self.get_category_by_code(category_code)
        if not category:
            raise LookupError("Invalid category code.")

        # Check if item already exists
        for item in self.categories[category]["items"]:
            if item.name.lower() == name.lower():
                item.stock += 1
                return "incremented"

        # New item
        price = float(input("Item price (AED): "))
        code = self.generate_item_code(category)
        self.categories[category]["items"].append(Item(code, name, price, stock=1))
        return "added"

    def remove_item(self, code):
        for cat in self.categories.values():
            for item in cat["items"]:
                if item.code == code:
                    cat["items"].remove(item)
                    return
        raise LookupError("Item not found.")

    def find_item(self, code):
        for cat in self.categories.values():
            for item in cat["items"]:
                if item.code == code:
                    return item
        return None

    # ---------------- PAYMENT ----------------
    def cash_payment(self, price):
        amount = float(input("Insert cash amount (AED): "))
        if amount < price:
            raise ValueError("Insufficient funds.")
        return amount - price

    def credit_payment(self):
        clear_screen()
        print("Authorizing purchase", end="")
        for _ in range(3):
            time.sleep(0.6)
            print(".", end="")
        print("\nPurchase successful!")
        time.sleep(1.2)

    # ---------------- PURCHASE ----------------
    def purchase_item(self, code):
        item = self.find_item(code)
        if not item:
            raise LookupError("Invalid item code.")
        if item.stock == 0:
            raise RuntimeError("Item is out of stock.")

        method = input("Payment method [Cash][Credit]: ").lower()
        change = None

        if method == "cash":
            change = self.cash_payment(item.price)
        elif method == "credit":
            self.credit_payment()
        else:
            raise ValueError("Invalid payment method.")

        item.stock -= 1
        clear_screen()

        print("ITEM DISPENSED")
        print(f"Item: {item.name}")
        print(f"Payment Method: {method.capitalize()}")
        if change is not None:
            print(f"Change Returned: AED {change:.2f}")

        choice = input("\nContinue? (Y/N): ").strip().lower()
        if choice != "y":
            clear_screen()
            print("Thank you for using the vending machine!")
            exit()

    # ---------------- ADMIN PANEL ----------------
    def admin_panel(self):
        while True:
            clear_screen()
            print("ADMIN PANEL")
            print("1 - Add Category")
            print("2 - Add / Restock Item")
            print("3 - Remove Item")
            print("4 - Exit")

            choice = input("Select option: ")

            try:
                if choice == "1":
                    name = input("New category name: ")
                    self.add_category(name)

                elif choice == "2":
                    clear_screen()
                    print("Available Categories:")
                    for name, data in self.categories.items():
                        print(f"[{data['code']}] {name}")

                    cat_code = input("\nEnter category code: ")
                    item_name = input("Item name: ")

                    result = self.add_or_increment_item(cat_code, item_name)
                    clear_screen()
                    if result == "incremented":
                        print("Existing item found. Stock incremented.")
                    else:
                        print("New item added.")

                    time.sleep(1.5)

                elif choice == "3":
                    code = input("Enter item code to remove: ")
                    self.remove_item(code)

                elif choice == "4":
                    break

                else:
                    raise ValueError

            except ValueError:
                clear_screen()
                print("Input error.")
                time.sleep(1.5)

            except LookupError:
                clear_screen()
                print("Invalid category or item code.")
                time.sleep(1.5)

            except Exception:
                clear_screen()
                print("Input error.")
                time.sleep(1.5)


# ---------------- MAIN ----------------
def main():
    vm = VendingMachine()

    vm.add_category("CHIPS")
    vm.add_category("SNACKS")
    vm.add_category("ENERGY DRINKS")

    vm.add_item = lambda c, n, p: vm.categories[c]["items"].append(
        Item(vm.generate_item_code(c), n, p)
    )

    vm.add_item("CHIPS", "Lays", 4.00)
    vm.add_item("CHIPS", "Pringles", 6.00)
    vm.add_item("CHIPS", "Doritos", 5.00)

    vm.add_item("SNACKS", "Chocolate Bar", 3.00)
    vm.add_item("SNACKS", "Cookies", 3.50)

    vm.add_item("ENERGY DRINKS", "Red Bull", 8.00)
    vm.add_item("ENERGY DRINKS", "Monster", 7.50)

    while True:
        try:
            vm.display_menu()
            user_input = input().strip()

            if user_input == "#9999*":
                vm.admin_panel()
            else:
                vm.purchase_item(user_input)

        except LookupError:
            clear_screen()
            print("Invalid item code.")
            time.sleep(1.5)

        except RuntimeError as e:
            clear_screen()
            print(e)
            time.sleep(1.5)

        except ValueError:
            clear_screen()
            print("Input error.")
            time.sleep(1.5)

        except Exception:
            clear_screen()
            print("Input error.")
            time.sleep(1.5)


if __name__ == "__main__":
    main()
