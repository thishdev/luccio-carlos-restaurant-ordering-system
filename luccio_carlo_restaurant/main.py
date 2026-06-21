"""Command-line interface for Luccio Carlo's restaurant system."""

from __future__ import annotations

from typing import List

from .menu_data import SESSION_LABELS, display_full_menu
from .services import RestaurantSystem


def prompt_text(message: str) -> str:
    return input(message).strip()


def prompt_int(message: str) -> int:
    return int(prompt_text(message))


def print_lines(lines: List[str]) -> None:
    print("\n".join(lines))


def read_codes(message: str) -> List[str]:
    raw = prompt_text(message)
    return [part.strip() for part in raw.split(",") if part.strip()]


def main() -> None:
    system = RestaurantSystem()

    while True:
        print()
        print("LUCCIO CARLO'S RESTAURANT SYSTEM")
        print()
        print("1. View table availability")
        print("2. Book table")
        print("3. Add diner order")
        print("4. Add beverage order")
        print("5. View kitchen order queue")
        print("6. Process next kitchen order")
        print("7. Generate table bill")
        print("8. View end-of-evening report")
        print("9. Run demo scenario")
        print("0. Exit")

        choice = prompt_text("Select an option: ")

        try:
            if choice == "1":
                session = prompt_text("Enter session (early/late): ")
                print_lines(system.view_table_availability(session))
                continue

            if choice == "2":
                session = prompt_text("Enter session (early/late): ")
                table_number = prompt_int("Enter table number (1-5): ")
                diner_count = prompt_int("Enter diner count (1-8): ")
                booking = system.book_table(session, table_number, diner_count)
                print(
                    f"Booked Table {booking.table_number} for {SESSION_LABELS[booking.session]} "
                    f"with {booking.diner_count} diners."
                )
                continue

            if choice == "3":
                session = prompt_text("Enter session (early/late): ")
                table_number = prompt_int("Enter table number (1-5): ")
                diner_number = prompt_int("Enter diner number: ")
                print(display_full_menu(system.menu_catalog))
                codes = read_codes("Enter food item codes separated by commas: ")
                added = system.add_items_to_diner(session, table_number, diner_number, codes)
                print(f"Added {len(added)} item(s) to the order.")
                continue

            if choice == "4":
                session = prompt_text("Enter session (early/late): ")
                table_number = prompt_int("Enter table number (1-5): ")
                diner_number = prompt_int("Enter diner number: ")
                print(display_full_menu(system.menu_catalog))
                codes = read_codes("Enter beverage codes separated by commas: ")
                added = system.add_items_to_diner(session, table_number, diner_number, codes)
                print(f"Added {len(added)} beverage item(s) to the order.")
                continue

            if choice == "5":
                print_lines(system.kitchen_queue_view())
                continue

            if choice == "6":
                order = system.process_next_kitchen_order()
                if order is None:
                    print("No kitchen orders waiting.")
                else:
                    print(f"Processed next order: {order.display_label()}")
                continue

            if choice == "7":
                session = prompt_text("Enter session (early/late): ")
                table_number = prompt_int("Enter table number (1-5): ")
                payment_method = prompt_text("Enter payment method (cash/credit card): ")
                tip_amount = float(prompt_text("Enter voluntary tip amount: "))
                system.generate_table_bill(session, table_number, payment_method, tip_amount)
                print_lines(system.table_bill_view(session, table_number))
                continue

            if choice == "8":
                print_lines(system.generate_evening_report())
                continue

            if choice == "9":
                print_lines(system.run_demo_scenario())
                continue

            if choice == "0":
                break

            print("Invalid option. Please choose a number from the menu.")

        except ValueError as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    main()
