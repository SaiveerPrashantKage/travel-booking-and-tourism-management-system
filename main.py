import csv
import json
import math
import shutil
from datetime import date
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
PACKAGES_FILE = DATA_DIR / 'travel_packages.csv'
DATA_FILE = DATA_DIR / 'travel_data.json'


# =====================================================
# INITIAL DATA
# =====================================================

travel_packages = [
    {"id": 1, "destination": "Paris", "duration": "5 days","price": 1200, "available_seats": 10},
    {"id": 2, "destination": "New York", "duration": "7 days","price": 1500, "available_seats": 5},
    {"id": 3, "destination": "Tokyo", "duration": "10 days","price": 2000, "available_seats": 2},
    {"id": 4, "destination": "Sydney", "duration": "8 days","price": 1800, "available_seats": 8},
    {"id": 5, "destination": "Rome", "duration": "6 days","price": 1300, "available_seats": 12}
]

customers = []
bookings = []
payments = []


def read_amount(prompt):
    value = float(input(prompt))
    if not math.isfinite(value):
        raise ValueError
    return value


def backup_bad_file(path):
    backup = path.with_name(path.name + ".bak")
    shutil.copy(path, backup)
    print("A copy of the unreadable file was saved as", backup.name)


# =====================================================
# FILE HANDLING
# =====================================================

def save_packages():
    with open(PACKAGES_FILE, "w", newline="", encoding="utf-8") as file:

        fields = [
            "id", "destination", "duration",
            "price", "available_seats"
        ]

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(travel_packages)


def load_packages():
    global travel_packages

    try:
        loaded_packages = []

        with open(PACKAGES_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            required_fields = {
                "id", "destination", "duration", "price", "available_seats"
            }
            if not reader.fieldnames or not required_fields.issubset(reader.fieldnames):
                raise ValueError("CSV is missing required columns")

            for row in reader:
                loaded_packages.append({
                    "id": int(row["id"]),
                    "destination": row["destination"],
                    "duration": row["duration"],
                    "price": float(row["price"]),
                    "available_seats": int(row["available_seats"])
                })

        if loaded_packages:
            travel_packages = loaded_packages

    except FileNotFoundError:
        print("Package file not found. Using default packages.")

    except (ValueError, KeyError):
        print("Invalid CSV data. Using default packages.")
        backup_bad_file(PACKAGES_FILE)


def save_data():
    data = {
        "customers": customers,
        "bookings": bookings,
        "payments": payments
    }

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_data():
    global customers, bookings, payments

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("JSON root must be an object")

        customers = data.get("customers", [])
        bookings = data.get("bookings", [])
        payments = data.get("payments", [])

        if not all(isinstance(items, list)
                   for items in (customers, bookings, payments)):
            raise ValueError("Customer, booking and payment data must be lists")

        # Support bookings saved by older versions.
        for booking in bookings:
            if not isinstance(booking, dict):
                raise ValueError("Invalid booking record")

            booking.setdefault("status", "Confirmed")
            booking.setdefault("paid_amount", 0)

            total_cost = float(booking.get("total_cost", 0))
            paid_amount = float(booking.get("paid_amount", 0))

            if "payment_status" not in booking:
                if paid_amount >= total_cost:
                    booking["payment_status"] = "Paid"
                elif paid_amount > 0:
                    booking["payment_status"] = "Partially Paid"
                else:
                    booking["payment_status"] = "Pending"

    except FileNotFoundError:
        print("No previous records found. Starting fresh.")

    except (json.JSONDecodeError, TypeError, AttributeError, ValueError):
        print("Invalid JSON data. Starting with empty records.")
        backup_bad_file(DATA_FILE)
        customers = []
        bookings = []
        payments = []


# =====================================================
# A. TRAVEL PACKAGE MANAGEMENT
# =====================================================

# 1. ADD PACKAGE

def add_package():
    print("\n===== ADD TRAVEL PACKAGE =====")

    try:
        pid = int(input("Enter Package ID: "))

        for package in travel_packages:
            if package["id"] == pid:
                print("Package ID already exists!")
                return

        if pid <= 0:
            print("Package ID must be greater than zero!")
            return

        destination = input("Enter Destination: ").strip()
        duration = input("Enter Duration: ").strip()
        if not destination or not duration:
            print("Destination and duration cannot be empty!")
            return

        price = read_amount("Enter Price: ")
        seats = int(input("Enter Available Seats: "))

        if price < 0 or seats < 0:
            print("Price and seats cannot be negative!")
            return

        package = {
            "id": pid,
            "destination": destination,
            "duration": duration,
            "price": price,
            "available_seats": seats
        }

        travel_packages.append(package)
        save_packages()

        print("Package added successfully!")

    except ValueError:
        print("Please enter valid numeric values!")


# 2. DISPLAY ALL PACKAGES

def display_all_packages():
    print("\n===== ALL TRAVEL PACKAGES =====")

    if not travel_packages:
        print("No packages available!")
        return

    for package in travel_packages:
        print("\nPackage ID:", package["id"])
        print("Destination:", package["destination"])
        print("Duration:", package["duration"])
        print("Price:", package["price"])
        print("Available Seats:", package["available_seats"])


# 3. SEARCH PACKAGE

def search_package():
    print("\n===== SEARCH PACKAGE =====")
    print("1. Search by Package ID")
    print("2. Search by Destination")

    choice = input("Enter your choice: ").strip()
    found = False

    if choice == "1":
        try:
            pid = int(input("Enter Package ID: "))

            for package in travel_packages:
                if package["id"] == pid:
                    print(package)
                    found = True

        except ValueError:
            print("Invalid Package ID!")
            return

    elif choice == "2":
        destination = input("Enter Destination: ").strip().lower()

        if not destination:
            print("Destination cannot be empty!")
            return

        for package in travel_packages:
            if destination in package["destination"].lower():
                print(package)
                found = True

    else:
        print("Invalid choice!")
        return

    if not found:
        print("Package not found!")


# 4. UPDATE PACKAGE

def update_package():
    print("\n===== UPDATE PACKAGE =====")

    try:
        pid = int(input("Enter Package ID: "))

        for package in travel_packages:

            if package["id"] == pid:

                print("1. Update Destination")
                print("2. Update Duration")
                print("3. Update Price")
                print("4. Update Available Seats")

                choice = input("Enter your choice: ").strip()

                if choice == "1":
                    value = input("Enter New Destination: ").strip()
                    if not value:
                        print("Destination cannot be empty!")
                        return
                    package["destination"] = value

                elif choice == "2":
                    value = input("Enter New Duration: ").strip()
                    if not value:
                        print("Duration cannot be empty!")
                        return
                    package["duration"] = value

                elif choice == "3":
                    price = read_amount("Enter New Price: ")

                    if price < 0:
                        print("Price cannot be negative!")
                        return

                    package["price"] = price

                elif choice == "4":
                    seats = int(input("Enter New Available Seats: "))

                    if seats < 0:
                        print("Seats cannot be negative!")
                        return

                    package["available_seats"] = seats

                else:
                    print("Invalid choice!")
                    return

                save_packages()
                print("Package updated successfully!")
                return

        print("Package not found!")

    except ValueError:
        print("Invalid input!")


# 5. DISPLAY PACKAGES WITHIN BUDGET

def budget_packages():
    print("\n===== PACKAGES WITHIN BUDGET =====")

    try:
        budget = read_amount("Enter Your Budget: ")
        found = False

        for package in travel_packages:
            if package["price"] <= budget:
                print(package)
                found = True

        if not found:
            print("No packages found within your budget.")

    except ValueError:
        print("Invalid budget!")


# 6. LIMITED AVAILABILITY

def limited_availability():
    print("\n===== LIMITED AVAILABILITY PACKAGES =====")

    try:
        limit = int(input("Show packages with seats up to: "))
    except ValueError:
        print("Please enter a whole number!")
        return

    found = False

    for package in travel_packages:

        if package["available_seats"] <= limit:
            print(package)
            found = True

    if not found:
        print("No packages have limited availability.")


# =====================================================
# B. BOOKING MANAGEMENT
# =====================================================

# 7. REGISTER CUSTOMER

def register_customer():
    print("\n===== CUSTOMER REGISTRATION =====")

    try:
        cid = int(input("Enter Customer ID: "))

        for customer in customers:
            if customer["customer_id"] == cid:
                print("Customer ID already exists!")
                return

        name = input("Enter Customer Name: ").strip()
        contact = input("Enter Contact Number: ").strip()
        if not name or not contact:
            print("Name and contact cannot be empty!")
            return

        customer = {
            "customer_id": cid,
            "name": name,
            "contact": contact
        }

        customers.append(customer)
        save_data()

        print("Customer registered successfully!")

    except ValueError:
        print("Invalid Customer ID!")


# 8. CREATE BOOKING

def create_booking():
    print("\n===== CREATE BOOKING =====")

    try:
        bid = int(input("Enter Booking ID: "))

        for booking in bookings:
            if booking["booking_id"] == bid:
                print("Booking ID already exists!")
                return

        cid = int(input("Enter Customer ID: "))

        customer_found = False

        for customer in customers:
            if customer["customer_id"] == cid:
                customer_found = True
                break

        if not customer_found:
            print("Customer not registered!")
            return

        pid = int(input("Enter Package ID: "))

        package_found = False

        for package in travel_packages:
            if package["id"] == pid:
                package_found = True
                break

        if not package_found:
            print("Package not found!")
            return

        print("\nDestination:", package["destination"])
        print("Price per Traveller:", package["price"])
        print("Available Seats:", package["available_seats"])

        travellers = int(input("Enter Number of Travellers: "))

        if travellers <= 0:
            print("Travellers must be greater than zero!")
            return

        if travellers > package["available_seats"]:
            print("Not enough seats available!")
            return

        total_cost = package["price"] * travellers

        previous_seats = package["available_seats"]

        # Update available seats
        package["available_seats"] -= travellers

        booking = {
            "booking_id": bid,
            "customer_id": cid,
            "package_id": pid,
            "travellers": travellers,
            "total_cost": total_cost,
            "paid_amount": 0,
            "payment_status": "Pending",
            "booking_date": date.today().isoformat(),
            "status": "Confirmed"
        }

        bookings.append(booking)

        save_packages()
        save_data()

        print("\n===== BOOKING SUCCESSFUL =====")
        print("Booking ID:", bid)
        print("Destination:", package["destination"])
        print("Travellers:", travellers)
        print("Total Booking Cost:", total_cost)

        print("\n===== UPDATED SEAT AVAILABILITY =====")
        print("Previous Seats:", previous_seats)
        print("Seats Booked:", travellers)
        print("Remaining Seats:", package["available_seats"])

        print("\nPayment Status: Pending")
        print("Use option 11 to record payment.")

    except ValueError:
        print("Please enter valid numeric values!")


# 9. CANCEL BOOKING

def cancel_booking():
    print("\n===== CANCEL BOOKING =====")

    try:
        bid = int(input("Enter Booking ID to cancel: "))

        for booking in bookings:

            if booking["booking_id"] == bid:

                if booking.get("status") == "Cancelled":
                    print("This booking is already cancelled!")
                    return

                for package in travel_packages:

                    if package["id"] == booking["package_id"]:

                        package["available_seats"] += booking["travellers"]

                        print("Updated Available Seats:",
                              package["available_seats"])
                        break

                booking["status"] = "Cancelled"

                if booking.get("paid_amount", 0) > 0:
                    booking["payment_status"] = "Refund Required"
                    print("Warning: Recorded payments are retained.")
                    print("A refund must be handled separately.")

                else:
                    booking["payment_status"] = "Cancelled"

                save_packages()
                save_data()

                print("Booking cancelled successfully!")
                return

        print("Booking not found!")

    except ValueError:
        print("Invalid Booking ID!")


# 10. DISPLAY CUSTOMERS AND BOOKINGS

def display_customers_bookings():
    print("\n===== REGISTERED CUSTOMERS =====")

    if not customers:
        print("No customers registered!")

    else:
        for customer in customers:
            print("\nCustomer ID:", customer["customer_id"])
            print("Name:", customer["name"])
            print("Contact:", customer["contact"])

    print("\n===== ALL BOOKINGS =====")

    if not bookings:
        print("No bookings available!")

    else:
        for booking in bookings:

            print("\nBooking ID:", booking["booking_id"])
            print("Customer ID:", booking["customer_id"])
            print("Package ID:", booking["package_id"])
            print("Travellers:", booking["travellers"])
            print("Total Cost:", booking["total_cost"])
            print("Paid Amount:", booking.get("paid_amount", 0))
            print("Payment Status:", booking.get("payment_status", "Pending"))
            print("Booking Status:", booking.get("status", "Confirmed"))
            print("Booking Date:", booking.get("booking_date", "Not available"))


# =====================================================
# D. PAYMENT RECORD MANAGEMENT
# =====================================================

# 11. RECORD PAYMENT

def record_payment():
    print("\n===== RECORD PAYMENT =====")

    try:
        bid = int(input("Enter Booking ID: "))

        selected_booking = None

        for booking in bookings:
            if booking["booking_id"] == bid:
                selected_booking = booking
                break

        if selected_booking is None:
            print("Booking not found!")
            return

        if selected_booking.get("status") == "Cancelled":
            print("Cannot record payment for a cancelled booking!")
            return

        payment_id = int(input("Enter Payment ID: "))

        for payment in payments:
            if payment["payment_id"] == payment_id:
                print("Payment ID already exists!")
                return

        total_cost = selected_booking["total_cost"]
        paid_amount = selected_booking.get("paid_amount", 0)

        balance = total_cost - paid_amount

        print("Total Booking Cost:", total_cost)
        print("Already Paid:", paid_amount)
        print("Remaining Balance:", balance)

        if balance <= 0:
            print("This booking is already fully paid!")
            return

        amount = read_amount("Enter Payment Amount: ")

        if amount <= 0:
            print("Payment must be greater than zero!")
            return

        if amount > balance:
            print("Payment cannot exceed the remaining balance!")
            return

        method = input("Enter Payment Method: ")

        payment = {
            "payment_id": payment_id,
            "booking_id": bid,
            "amount": amount,
            "payment_method": method,
            "payment_date": date.today().isoformat()
        }

        payments.append(payment)

        selected_booking["paid_amount"] += amount

        selected_booking["paid_amount"] = round(
            selected_booking["paid_amount"], 2
        )

        if round(selected_booking["paid_amount"], 2) >= round(total_cost, 2):
            selected_booking["payment_status"] = "Paid"

        else:
            selected_booking["payment_status"] = "Partially Paid"

        save_data()

        print("\n===== PAYMENT RECORDED SUCCESSFULLY =====")
        print("Payment ID:", payment_id)
        print("Amount Paid:", amount)
        print("Total Paid:", selected_booking["paid_amount"])
        print("Remaining Balance:",
              total_cost - selected_booking["paid_amount"])
        print("Payment Status:",
              selected_booking["payment_status"])

    except ValueError:
        print("Invalid numeric input!")


# 12. DISPLAY PAYMENT RECORDS

def display_payment_records():
    print("\n===== PAYMENT RECORDS =====")

    if not payments:
        print("No payment records available!")
        return

    for payment in payments:

        print("\nPayment ID:", payment["payment_id"])
        print("Booking ID:", payment["booking_id"])
        print("Amount:", payment["amount"])
        print("Payment Method:", payment["payment_method"])
        print("Payment Date:", payment["payment_date"])

    print("\n===== PAYMENT SUMMARY =====")

    total_collected = 0

    for payment in payments:
        total_collected += payment["amount"]

    print("Number of Payments:", len(payments))
    print("Total Amount Collected:", total_collected)


# =====================================================
# C. TOURISM ANALYTICS
# =====================================================

# 13. TOP 3 MOST POPULAR DESTINATIONS

def top_3_popular_destinations():
    print("\n===== TOP 3 MOST POPULAR DESTINATIONS =====")

    popularity = {}

    for package in travel_packages:
        destination = package["destination"].title()

        if destination not in popularity:
            popularity[destination] = 0

    for booking in bookings:

        if booking.get("status") == "Cancelled":
            continue

        for package in travel_packages:

            if booking["package_id"] == package["id"]:

                destination = package["destination"].title()

                popularity[destination] += booking["travellers"]
                break

    sorted_destinations = sorted(
        popularity.items(),
        key=lambda x: x[1],
        reverse=True
    )

    count = 0

    for destination, travellers in sorted_destinations:

        if travellers > 0:

            count += 1

            print("\nRank:", count)
            print("Destination:", destination)
            print("Total Travellers:", travellers)

            if count == 3:
                break

    if count == 0:
        print("No booking data available!")


# 14. TOTAL BOOKING REVENUE

def total_booking_revenue():
    print("\n===== TOTAL BOOKING REVENUE =====")

    total_revenue = 0
    count = 0

    for booking in bookings:

        if booking.get("status") != "Cancelled":
            total_revenue += booking["total_cost"]
            count += 1

    print("Total Confirmed Bookings:", count)
    print("Total Booking Revenue: Rs.", total_revenue)


# 15. HIGHEST REVENUE PACKAGE

def highest_revenue_package():
    print("\n===== HIGHEST REVENUE PACKAGE =====")

    if not bookings:
        print("No bookings available!")
        return

    if not travel_packages:
        print("No travel packages available!")
        return

    revenue = {}

    for package in travel_packages:
        revenue[package["id"]] = 0

    for booking in bookings:

        if booking.get("status") == "Cancelled":
            continue

        pid = booking["package_id"]

        if pid in revenue:
            revenue[pid] += booking["total_cost"]

    highest_id = max(revenue, key=revenue.get)

    if revenue[highest_id] == 0:
        print("No confirmed booking revenue available!")
        return

    for package in travel_packages:

        if package["id"] == highest_id:

            print("Package ID:", highest_id)
            print("Destination:", package["destination"])
            print("Total Revenue:", revenue[highest_id])
            return


# 16. AVERAGE BOOKING VALUE

def average_booking_value():
    print("\n===== AVERAGE BOOKING VALUE =====")

    total = 0
    count = 0

    for booking in bookings:

        if booking.get("status") != "Cancelled":
            total += booking["total_cost"]
            count += 1

    if count == 0:
        print("No confirmed bookings available!")
        return

    average = total / count

    print("Total Bookings:", count)
    print("Average Booking Value:", average)


# 17. DESTINATION-WISE BOOKING STATISTICS

def destination_wise_statistics():
    print("\n===== DESTINATION-WISE BOOKING STATISTICS =====")

    statistics = {}

    for package in travel_packages:

        destination = package["destination"].title()

        if destination not in statistics:
            statistics[destination] = {
                "bookings": 0,
                "travellers": 0,
                "revenue": 0
            }

    for booking in bookings:

        if booking.get("status") == "Cancelled":
            continue

        for package in travel_packages:

            if booking["package_id"] == package["id"]:

                destination = package["destination"].title()

                statistics[destination]["bookings"] += 1
                statistics[destination]["travellers"] += booking["travellers"]
                statistics[destination]["revenue"] += booking["total_cost"]

                break

    for destination, details in statistics.items():

        print("\nDestination:", destination)
        print("Number of Bookings:", details["bookings"])
        print("Total Travellers:", details["travellers"])
        print("Total Revenue:", details["revenue"])


# 18. FREQUENTLY TRAVELLING CUSTOMERS

def frequently_travelling_customers():
    print("\n===== FREQUENTLY TRAVELLING CUSTOMERS =====")

    customer_count = {}

    for booking in bookings:

        if booking.get("status") == "Cancelled":
            continue

        cid = booking["customer_id"]

        if cid not in customer_count:
            customer_count[cid] = 0

        customer_count[cid] += 1

    if not customer_count:
        print("No confirmed bookings available!")
        return

    highest = max(customer_count.values())

    print("Maximum Number of Bookings:", highest)

    for cid, count in customer_count.items():

        if count == highest:

            for customer in customers:

                if customer["customer_id"] == cid:

                    print("\nCustomer Name:", customer["name"])
                    print("Customer ID:", cid)
                    print("Number of Bookings:", count)
                    break


# =====================================================
# D. MONTHLY BOOKING AND REVENUE REPORT
# =====================================================

# 19. MONTHLY BOOKING AND REVENUE REPORT

def monthly_report():
    print("\n===== MONTHLY BOOKING AND REVENUE REPORT =====")

    monthly_data = {}

    for booking in bookings:

        if booking.get("status") == "Cancelled":
            continue

        booking_date = booking.get("booking_date")

        if not booking_date:
            continue

        month = booking_date[:7]

        if month not in monthly_data:

            monthly_data[month] = {
                "bookings": 0,
                "revenue": 0
            }

        monthly_data[month]["bookings"] += 1
        monthly_data[month]["revenue"] += booking["total_cost"]

    if not monthly_data:
        print("No dated confirmed bookings available!")
        return

    for month, details in sorted(monthly_data.items()):

        print("\nMonth:", month)
        print("Total Bookings:", details["bookings"])
        print("Total Revenue:", details["revenue"])


# =====================================================
# MAIN MENU
# =====================================================

print("RUNNING NEW VERSION:", __file__)
load_packages()
load_data()


print("\n========================================")
print("       TRAVELEASE MANAGEMENT SYSTEM")
print("========================================")

print("\nA. TRAVEL PACKAGE MANAGEMENT")
print("1. Add Travel Package")
print("2. Display All Travel Packages")
print("3. Search Package")
print("4. Update Package Details")
print("5. Display Packages Within Budget")
print("6. Identify Limited Availability Packages")

print("\nB. BOOKING MANAGEMENT")
print("7. Register Customer")
print("8. Create Booking")
print("9. Cancel Booking")
print("10. Display Customers and Bookings")

print("\nD. PAYMENT MANAGEMENT")
print("11. Record Payment")
print("12. Display Payment Records")

print("\nC. TOURISM ANALYTICS")
print("13. Top 3 Most Popular Destinations")
print("14. Total Booking Revenue")
print("15. Highest Revenue Travel Package")
print("16. Average Booking Value")
print("17. Destination-wise Booking Statistics")
print("18. Frequently Travelling Customers")

print("\nD. REPORTS")
print("19. Monthly Booking and Revenue Report")

print("\n20. Exit")

choice = input("\nEnter Your Choice: ").strip()

if choice == "1":
    add_package()

elif choice == "2":
    display_all_packages()

elif choice == "3":
    search_package()

elif choice == "4":
    update_package()

elif choice == "5":
    budget_packages()

elif choice == "6":
    limited_availability()

elif choice == "7":
    register_customer()

elif choice == "8":
    create_booking()

elif choice == "9":
    cancel_booking()

elif choice == "10":
    display_customers_bookings()

elif choice == "11":
    record_payment()

elif choice == "12":
    display_payment_records()

elif choice == "13":
    top_3_popular_destinations()

elif choice == "14":
    total_booking_revenue()

elif choice == "15":
    highest_revenue_package()

elif choice == "16":
    average_booking_value()

elif choice == "17":
    destination_wise_statistics()

elif choice == "18":
    frequently_travelling_customers()

elif choice == "19":
    monthly_report()

elif choice == "20":

    print("\n========================================")
    print("             FINAL REPORT")
    print("========================================")

    top_3_popular_destinations()
    total_booking_revenue()
    highest_revenue_package()
    average_booking_value()
    display_payment_records()
    monthly_report()
    save_packages()
    save_data()

    print("\nAll records saved successfully!")
    print("Thank you for using TravelEase!")

else:
    print("Invalid choice! Please try again!")
