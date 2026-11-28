import sqlite3
from datetime import date
from pathlib import Path


DB_NAME = Path(__file__).resolve().parent / "labtrack.db"


# Connect to the database
def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


# Display records in the terminal
def display_records(records):
    if not records:
        print("\nNo records found.")
        return

    columns = records[0].keys()

    widths = [
        max(
            len(column),
            max(len(str(row[column])) for row in records)
        )
        for column in columns
    ]

    print()
    print(" | ".join(
        column.ljust(width)
        for column, width in zip(columns, widths)
    ))

    print("-+-".join("-" * width for width in widths))

    for row in records:
        print(" | ".join(
            str(row[column]).ljust(width)
            for column, width in zip(columns, widths)
        ))

    print(f"\nTotal records: {len(records)}")


# View all patients
def view_patients(conn):
    records = conn.execute("""
        SELECT *
        FROM Patients
        ORDER BY patient_id
    """).fetchall()

    display_records(records)

# Input validation
def get_required_input(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("This field cannot be empty.")


def get_id(prompt):
    while True:
        try:
            value = int(input(prompt))

            if value > 0:
                return value

            print("ID must be positive.")

        except ValueError:
            print("Please enter a valid integer.")


def get_date(prompt, default=None):
    while True:
        value = input(prompt).strip()

        if not value and default is not None:
            return default

        try:
            parsed_date = date.fromisoformat(value)

            if parsed_date.isoformat() != value:
                print("Use YYYY-MM-DD format.")
                continue

            if parsed_date > date.today():
                print("Date cannot be in the future.")
                continue

            return value

        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")
# Add a new patient
def add_patient(conn):
    print("\n--- Register Patient ---")

    first_name = get_required_input("First name: ")
    last_name = get_required_input("Last name: ")
    dob = get_date("Date of birth (YYYY-MM-DD): ")
    phone = input("Phone number (optional): ").strip()

    try:
        with conn:
            cursor = conn.execute("""
                INSERT INTO Patients
                    (first_name, last_name,
                     date_of_birth, phone)
                VALUES (?, ?, ?, ?)
            """, (first_name, last_name, dob, phone or None))

        print("\nPatient registered successfully.")
        print(f"Patient ID: {cursor.lastrowid}")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")
# Update an existing patient
def update_patient(conn):
    print("\n--- Update Patient ---")

    patient_id = get_id("Patient ID: ")

    patient = conn.execute("""
        SELECT *
        FROM Patients
        WHERE patient_id = ?
    """, (patient_id,)).fetchone()

    if patient is None:
        print("\nPatient not found.")
        return

    print("Press Enter to keep the current value.")

    first_name = input(
        f"First name [{patient['first_name']}]: "
    ).strip() or patient["first_name"]

    last_name = input(
        f"Last name [{patient['last_name']}]: "
    ).strip() or patient["last_name"]

    dob = get_date(
        f"Date of birth [{patient['date_of_birth']}]: ",
        patient["date_of_birth"]
    )

    phone = input(
        f"Phone [{patient['phone']}]: "
    ).strip()

    if not phone:
        phone = patient["phone"]
    elif phone.lower() == "none":
        phone = None

    try:
        with conn:
            conn.execute("""
                UPDATE Patients
                SET first_name = ?,
                    last_name = ?,
                    date_of_birth = ?,
                    phone = ?
                WHERE patient_id = ?
            """, (first_name, last_name, dob,
                  phone, patient_id))

        print("\nPatient updated successfully.")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")
# Delete a patient
def delete_patient(conn):
    print("\n--- Delete Patient ---")

    patient_id = get_id("Patient ID: ")

    patient = conn.execute("""
        SELECT *
        FROM Patients
        WHERE patient_id = ?
    """, (patient_id,)).fetchone()

    if patient is None:
        print("\nPatient not found.")
        return

    print(
        f"Patient: {patient['first_name']} "
        f"{patient['last_name']}"
    )

    confirm = input(
        "Confirm deletion (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("\nDeletion cancelled.")
        return

    try:
        with conn:
            conn.execute("""
                DELETE FROM Patients
                WHERE patient_id = ?
            """, (patient_id,))

        print("\nPatient deleted successfully.")

    except sqlite3.IntegrityError:
        print("\nCannot delete this patient.")
        print("The patient has existing laboratory orders.")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")
# Search for patients
def search_patients(conn):
    print("\n--- Search Patients ---")

    keyword = get_required_input(
        "Enter patient name or phone number: "
    )

    pattern = f"%{keyword}%"

    records = conn.execute("""
        SELECT *
        FROM Patients
        WHERE first_name LIKE ?
           OR last_name LIKE ?
           OR (first_name || ' ' || last_name) LIKE ?
           OR phone LIKE ?
        ORDER BY last_name, first_name
    """, (pattern, pattern, pattern, pattern)).fetchall()

    display_records(records)
# Patient management submenu
def patient_menu(conn):
    while True:
        print("\n" + "=" * 35)
        print("       PATIENT MANAGEMENT")
        print("=" * 35)

        print("1. Register patient")
        print("2. View all patients")
        print("3. Update patient")
        print("4. Delete patient")
        print("5. Search patients")
        print("6. Return to main menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_patient(conn)

        elif choice == "2":
            view_patients(conn)

        elif choice == "3":
            update_patient(conn)

        elif choice == "4":
            delete_patient(conn)

        elif choice == "5":
            search_patients(conn)

        elif choice == "6":
            break

        else:
            print("\nInvalid choice. Please enter 1-6.")
# View all technicians
def view_technicians(conn):
    records = conn.execute("""
        SELECT *
        FROM Technicians
        ORDER BY technician_id
    """).fetchall()

    display_records(records)


# Validate email addresses
def get_email(prompt, default=None):
    while True:
        email = input(prompt).strip()

        if not email and default is not None:
            return default

        parts = email.split("@")

        if (
            len(parts) == 2
            and parts[0]
            and "." in parts[1]
            and not parts[1].startswith(".")
            and not parts[1].endswith(".")
            and not any(c.isspace() for c in email)
        ):
            return email

        print("Please enter a valid email address.")


# Register a technician
def add_technician(conn):
    print("\n--- Register Technician ---")

    first_name = get_required_input("First name: ")
    last_name = get_required_input("Last name: ")
    email = get_email("Email: ")
    specialization = get_required_input("Specialization: ")

    try:
        with conn:
            cursor = conn.execute("""
                INSERT INTO Technicians
                    (first_name, last_name,
                     email, specialization)
                VALUES (?, ?, ?, ?)
            """, (first_name, last_name,
                  email, specialization))

        print("\nTechnician registered successfully.")
        print(f"Technician ID: {cursor.lastrowid}")

    except sqlite3.IntegrityError as error:
        print(f"\nRegistration failed: {error}")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Update a technician
def update_technician(conn):
    print("\n--- Update Technician ---")

    technician_id = get_id("Technician ID: ")

    technician = conn.execute("""
        SELECT *
        FROM Technicians
        WHERE technician_id = ?
    """, (technician_id,)).fetchone()

    if technician is None:
        print("\nTechnician not found.")
        return

    print("Press Enter to keep the current value.")

    first_name = input(
        f"First name [{technician['first_name']}]: "
    ).strip() or technician["first_name"]

    last_name = input(
        f"Last name [{technician['last_name']}]: "
    ).strip() or technician["last_name"]

    email = get_email(
        f"Email [{technician['email']}]: ",
        technician["email"]
    )

    specialization = input(
        f"Specialization [{technician['specialization']}]: "
    ).strip() or technician["specialization"]

    try:
        with conn:
            conn.execute("""
                UPDATE Technicians
                SET first_name = ?,
                    last_name = ?,
                    email = ?,
                    specialization = ?
                WHERE technician_id = ?
            """, (first_name, last_name, email,
                  specialization, technician_id))

        print("\nTechnician updated successfully.")

    except sqlite3.IntegrityError as error:
        print(f"\nUpdate failed: {error}")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Delete a technician
def delete_technician(conn):
    print("\n--- Delete Technician ---")

    technician_id = get_id("Technician ID: ")

    technician = conn.execute("""
        SELECT *
        FROM Technicians
        WHERE technician_id = ?
    """, (technician_id,)).fetchone()

    if technician is None:
        print("\nTechnician not found.")
        return

    print(
        f"Technician: {technician['first_name']} "
        f"{technician['last_name']}"
    )

    confirm = input(
        "Confirm deletion (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("\nDeletion cancelled.")
        return

    try:
        with conn:
            conn.execute("""
                DELETE FROM Technicians
                WHERE technician_id = ?
            """, (technician_id,))

        print("\nTechnician deleted successfully.")

    except sqlite3.IntegrityError:
        print("\nCannot delete this technician.")
        print("The technician has existing laboratory orders.")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Search technicians
def search_technicians(conn):
    print("\n--- Search Technicians ---")

    keyword = get_required_input(
        "Enter name, email or specialization: "
    )

    pattern = f"%{keyword}%"

    records = conn.execute("""
        SELECT *
        FROM Technicians
        WHERE first_name LIKE ?
           OR last_name LIKE ?
           OR (first_name || ' ' || last_name) LIKE ?
           OR email LIKE ?
           OR specialization LIKE ?
        ORDER BY last_name, first_name
    """, (pattern, pattern, pattern,
          pattern, pattern)).fetchall()

    display_records(records)


# Technician management submenu
def technician_menu(conn):
    while True:
        print("\n" + "=" * 35)
        print("      TECHNICIAN MANAGEMENT")
        print("=" * 35)

        print("1. Register technician")
        print("2. View all technicians")
        print("3. Update technician")
        print("4. Delete technician")
        print("5. Search technicians")
        print("6. Return to main menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_technician(conn)

        elif choice == "2":
            view_technicians(conn)

        elif choice == "3":
            update_technician(conn)

        elif choice == "4":
            delete_technician(conn)

        elif choice == "5":
            search_technicians(conn)

        elif choice == "6":
            break

        else:
            print("\nInvalid choice. Please enter 1-6.")
# Validate numerical input
def get_number(prompt, default=None):
    import math

    while True:
        value = input(prompt).strip()

        if not value and default is not None:
            return default

        try:
            number = float(value)

            if not math.isfinite(number):
                print("Please enter a finite number.")
                continue

            if number < 0:
                print("Value cannot be negative.")
                continue

            return number

        except ValueError:
            print("Please enter a valid number.")


# Validate laboratory reference ranges
def get_reference_range(default_min=None, default_max=None):
    while True:
        reference_min = get_number(
            "Minimum reference value: ",
            default_min
        )

        reference_max = get_number(
            "Maximum reference value: ",
            default_max
        )

        if reference_min <= reference_max:
            return reference_min, reference_max

        print("Minimum cannot exceed maximum.")
        print("Please re-enter the reference range.")


# View all laboratory tests
def view_lab_tests(conn):
    records = conn.execute("""
        SELECT *
        FROM LabTests
        ORDER BY test_id
    """).fetchall()

    display_records(records)


# Add a laboratory test
def add_lab_test(conn):
    print("\n--- Add Laboratory Test ---")

    test_name = get_required_input("Test name: ")
    category = get_required_input("Category: ")
    unit = get_required_input("Measurement unit: ")

    reference_min, reference_max = get_reference_range()

    try:
        with conn:
            cursor = conn.execute("""
                INSERT INTO LabTests
                    (test_name, category, unit,
                     reference_min, reference_max)
                VALUES (?, ?, ?, ?, ?)
            """, (test_name, category, unit,
                  reference_min, reference_max))

        print("\nLaboratory test added successfully.")
        print(f"Test ID: {cursor.lastrowid}")

    except sqlite3.IntegrityError as error:
        print(f"\nUnable to add test: {error}")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Update a laboratory test
def update_lab_test(conn):
    print("\n--- Update Laboratory Test ---")

    test_id = get_id("Test ID: ")

    test = conn.execute("""
        SELECT *
        FROM LabTests
        WHERE test_id = ?
    """, (test_id,)).fetchone()

    if test is None:
        print("\nLaboratory test not found.")
        return

    print("Press Enter to keep the current value.")

    test_name = input(
        f"Test name [{test['test_name']}]: "
    ).strip() or test["test_name"]

    category = input(
        f"Category [{test['category']}]: "
    ).strip() or test["category"]

    unit = input(
        f"Unit [{test['unit']}]: "
    ).strip() or test["unit"]

    print(
        f"Current reference range: "
        f"{test['reference_min']} - "
        f"{test['reference_max']}"
    )

    reference_min, reference_max = get_reference_range(
        test["reference_min"],
        test["reference_max"]
    )

    try:
        with conn:
            conn.execute("""
                UPDATE LabTests
                SET test_name = ?,
                    category = ?,
                    unit = ?,
                    reference_min = ?,
                    reference_max = ?
                WHERE test_id = ?
            """, (test_name, category, unit,
                  reference_min, reference_max, test_id))

        print("\nLaboratory test updated successfully.")

    except sqlite3.IntegrityError as error:
        print(f"\nUpdate failed: {error}")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Delete a laboratory test
def delete_lab_test(conn):
    print("\n--- Delete Laboratory Test ---")

    test_id = get_id("Test ID: ")

    test = conn.execute("""
        SELECT *
        FROM LabTests
        WHERE test_id = ?
    """, (test_id,)).fetchone()

    if test is None:
        print("\nLaboratory test not found.")
        return

    print(f"Test: {test['test_name']}")

    confirm = input(
        "Confirm deletion (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("\nDeletion cancelled.")
        return

    try:
        with conn:
            conn.execute("""
                DELETE FROM LabTests
                WHERE test_id = ?
            """, (test_id,))

        print("\nLaboratory test deleted successfully.")

    except sqlite3.IntegrityError:
        print("\nCannot delete this laboratory test.")
        print("The test is associated with existing orders.")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Search laboratory tests
def search_lab_tests(conn):
    print("\n--- Search Laboratory Tests ---")

    keyword = get_required_input(
        "Enter test name, category or unit: "
    )

    pattern = f"%{keyword}%"

    records = conn.execute("""
        SELECT *
        FROM LabTests
        WHERE test_name LIKE ?
           OR category LIKE ?
           OR unit LIKE ?
        ORDER BY category, test_name
    """, (pattern, pattern, pattern)).fetchall()

    display_records(records)


# Laboratory test management submenu
def lab_test_menu(conn):
    while True:
        print("\n" + "=" * 40)
        print("      LABORATORY TEST MANAGEMENT")
        print("=" * 40)

        print("1. Add laboratory test")
        print("2. View all laboratory tests")
        print("3. Update laboratory test")
        print("4. Delete laboratory test")
        print("5. Search laboratory tests")
        print("6. Return to main menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_lab_test(conn)

        elif choice == "2":
            view_lab_tests(conn)

        elif choice == "3":
            update_lab_test(conn)

        elif choice == "4":
            delete_lab_test(conn)

        elif choice == "5":
            search_lab_tests(conn)

        elif choice == "6":
            break

        else:
            print("\nInvalid choice. Please enter 1-6.")
# Create a laboratory test order
def add_test_order(conn):
    print("\n--- Create Test Order ---")

    view_patients(conn)
    patient_id = get_id("Patient ID: ")

    patient = conn.execute("""
        SELECT *
        FROM Patients
        WHERE patient_id = ?
    """, (patient_id,)).fetchone()

    if patient is None:
        print("\nPatient not found.")
        return

    view_technicians(conn)
    technician_id = get_id("Technician ID: ")

    technician = conn.execute("""
        SELECT *
        FROM Technicians
        WHERE technician_id = ?
    """, (technician_id,)).fetchone()

    if technician is None:
        print("\nTechnician not found.")
        return

    order_date = get_date(
        "Order date (YYYY-MM-DD, Enter for today): ",
        date.today().isoformat()
    )

    view_lab_tests(conn)

    test_ids = []

    print("\nEnter the IDs of the requested tests.")
    print("Enter 0 when finished.")

    while True:
        value = input("Test ID: ").strip()

        if value == "0":
            break

        try:
            test_id = int(value)
        except ValueError:
            print("Please enter a valid integer.")
            continue

        test = conn.execute("""
            SELECT test_name
            FROM LabTests
            WHERE test_id = ?
        """, (test_id,)).fetchone()

        if test is None:
            print("Laboratory test not found.")
            continue

        if test_id in test_ids:
            print("This test is already in the order.")
            continue

        test_ids.append(test_id)
        print(f"Added: {test['test_name']}")

    if not test_ids:
        print("\nOrder cancelled. No tests selected.")
        return

    try:
        with conn:
            cursor = conn.execute("""
                INSERT INTO TestOrders
                    (patient_id, technician_id, order_date)
                VALUES (?, ?, ?)
            """, (patient_id, technician_id, order_date))

            order_id = cursor.lastrowid

            for test_id in test_ids:
                conn.execute("""
                    INSERT INTO TestResults
                        (order_id, test_id,
                         result_value, result_date)
                    VALUES (?, ?, NULL, NULL)
                """, (order_id, test_id))

        print("\nTest order created successfully.")
        print(f"Order ID: {order_id}")
        print(f"Tests ordered: {len(test_ids)}")

    except sqlite3.Error as error:
        print(f"\nUnable to create order: {error}")


# View all laboratory orders
def view_test_orders(conn):
    records = conn.execute("""
        SELECT
            o.order_id,
            p.first_name || ' ' || p.last_name AS patient,
            t.first_name || ' ' || t.last_name AS technician,
            o.order_date,
            COUNT(r.test_id) AS total_tests,
            COUNT(r.result_value) AS completed_tests,
            COUNT(r.test_id) - COUNT(r.result_value)
                AS pending_tests
        FROM TestOrders o
        INNER JOIN Patients p
            ON o.patient_id = p.patient_id
        INNER JOIN Technicians t
            ON o.technician_id = t.technician_id
        LEFT JOIN TestResults r
            ON o.order_id = r.order_id
        GROUP BY o.order_id
        ORDER BY o.order_id
    """).fetchall()

    display_records(records)


# View the details of a specific order
def view_order_details(conn):
    print("\n--- View Order Details ---")

    order_id = get_id("Order ID: ")

    order = conn.execute("""
        SELECT
            o.order_id,
            p.first_name || ' ' || p.last_name AS patient,
            t.first_name || ' ' || t.last_name AS technician,
            o.order_date
        FROM TestOrders o
        INNER JOIN Patients p
            ON o.patient_id = p.patient_id
        INNER JOIN Technicians t
            ON o.technician_id = t.technician_id
        WHERE o.order_id = ?
    """, (order_id,)).fetchone()

    if order is None:
        print("\nOrder not found.")
        return

    print(f"\nOrder ID: {order['order_id']}")
    print(f"Patient: {order['patient']}")
    print(f"Technician: {order['technician']}")
    print(f"Order date: {order['order_date']}")

    records = conn.execute("""
        SELECT
            l.test_id,
            l.test_name,
            l.category,
            r.result_value,
            l.unit,
            l.reference_min,
            l.reference_max,
            r.result_date,
            CASE
                WHEN r.result_value IS NULL THEN 'Pending'
                WHEN r.result_value < l.reference_min
                    THEN 'Low'
                WHEN r.result_value > l.reference_max
                    THEN 'High'
                ELSE 'Normal'
            END AS status
        FROM TestResults r
        INNER JOIN LabTests l
            ON r.test_id = l.test_id
        WHERE r.order_id = ?
        ORDER BY l.test_id
    """, (order_id,)).fetchall()

    display_records(records)


# Update an existing laboratory order
def update_test_order(conn):
    print("\n--- Update Test Order ---")

    order_id = get_id("Order ID: ")

    order = conn.execute("""
        SELECT *
        FROM TestOrders
        WHERE order_id = ?
    """, (order_id,)).fetchone()

    if order is None:
        print("\nOrder not found.")
        return

    print("Press Enter to keep the current value.")

    view_technicians(conn)

    while True:
        value = input(
            f"Technician ID [{order['technician_id']}]: "
        ).strip()

        if not value:
            technician_id = order["technician_id"]
            break

        try:
            technician_id = int(value)
        except ValueError:
            print("Please enter a valid integer.")
            continue

        technician = conn.execute("""
            SELECT technician_id
            FROM Technicians
            WHERE technician_id = ?
        """, (technician_id,)).fetchone()

        if technician is not None:
            break

        print("Technician not found.")

    order_date = get_date(
        f"Order date [{order['order_date']}]: ",
        order["order_date"]
    )

    invalid_result = conn.execute("""
        SELECT 1
        FROM TestResults
        WHERE order_id = ?
          AND result_date < ?
        LIMIT 1
    """, (order_id, order_date)).fetchone()

    if invalid_result is not None:
        print("\nOrder date cannot be after a result date.")
        return

    try:
        with conn:
            conn.execute("""
                UPDATE TestOrders
                SET technician_id = ?,
                    order_date = ?
                WHERE order_id = ?
            """, (technician_id, order_date, order_id))

        print("\nTest order updated successfully.")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Delete a laboratory order
def delete_test_order(conn):
    print("\n--- Delete Test Order ---")

    order_id = get_id("Order ID: ")

    order = conn.execute("""
        SELECT *
        FROM TestOrders
        WHERE order_id = ?
    """, (order_id,)).fetchone()

    if order is None:
        print("\nOrder not found.")
        return

    completed = conn.execute("""
        SELECT COUNT(*)
        FROM TestResults
        WHERE order_id = ?
          AND result_value IS NOT NULL
    """, (order_id,)).fetchone()[0]

    if completed > 0:
        print("\nCannot delete this order.")
        print("The order contains completed laboratory results.")
        return

    print(f"Order ID: {order_id}")
    print(f"Order date: {order['order_date']}")
    print("Associated pending tests will also be deleted.")

    confirm = input(
        "Confirm deletion (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("\nDeletion cancelled.")
        return

    try:
        with conn:
            conn.execute("""
                DELETE FROM TestOrders
                WHERE order_id = ?
            """, (order_id,))

        print("\nTest order deleted successfully.")

    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")


# Test order management submenu
def test_order_menu(conn):
    while True:
        print("\n" + "=" * 40)
        print("         TEST ORDER MANAGEMENT")
        print("=" * 40)

        print("1. Create test order")
        print("2. View all test orders")
        print("3. View order details")
        print("4. Update test order")
        print("5. Delete test order")
        print("6. Return to main menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_test_order(conn)

        elif choice == "2":
            view_test_orders(conn)

        elif choice == "3":
            view_order_details(conn)

        elif choice == "4":
            update_test_order(conn)

        elif choice == "5":
            delete_test_order(conn)

        elif choice == "6":
            break

        else:
            print("\nInvalid choice. Please enter 1-6.")
# ==========================================
# RESULT MANAGEMENT
# ==========================================

def view_pending_results(conn):
    print("\n--- Pending Laboratory Tests ---")

    records = conn.execute("""
        SELECT
            tr.order_id,
            tr.test_id,
            p.first_name || ' ' || p.last_name AS patient,
            lt.test_name,
            o.order_date,
            lt.unit
        FROM TestResults tr
        INNER JOIN TestOrders o
            ON tr.order_id = o.order_id
        INNER JOIN Patients p
            ON o.patient_id = p.patient_id
        INNER JOIN LabTests lt
            ON tr.test_id = lt.test_id
        WHERE tr.result_value IS NULL
        ORDER BY tr.order_id, tr.test_id
    """).fetchall()

    display_records(records)


def view_completed_results(conn):
    print("\n--- Completed Laboratory Results ---")

    records = conn.execute("""
        SELECT
            tr.order_id,
            tr.test_id,
            p.first_name || ' ' || p.last_name AS patient,
            lt.test_name,
            tr.result_value,
            lt.unit,
            lt.reference_min,
            lt.reference_max,
            tr.result_date,
            CASE
                WHEN tr.result_value < lt.reference_min
                    THEN 'Low'
                WHEN tr.result_value > lt.reference_max
                    THEN 'High'
                ELSE 'Normal'
            END AS status
        FROM TestResults tr
        INNER JOIN TestOrders o
            ON tr.order_id = o.order_id
        INNER JOIN Patients p
            ON o.patient_id = p.patient_id
        INNER JOIN LabTests lt
            ON tr.test_id = lt.test_id
        WHERE tr.result_value IS NOT NULL
        ORDER BY tr.order_id, tr.test_id
    """).fetchall()

    display_records(records)


def find_result(conn, order_id, test_id):
    return conn.execute("""
        SELECT
            tr.order_id,
            tr.test_id,
            tr.result_value,
            tr.result_date,
            lt.test_name,
            lt.unit,
            lt.reference_min,
            lt.reference_max,
            o.order_date
        FROM TestResults tr
        INNER JOIN LabTests lt
            ON tr.test_id = lt.test_id
        INNER JOIN TestOrders o
            ON tr.order_id = o.order_id
        WHERE tr.order_id = ?
            AND tr.test_id = ?
    """, (order_id, test_id)).fetchone()


def get_result_value(prompt, default=None):
    import math

    while True:
        value = input(prompt).strip()

        if value == "" and default is not None:
            return default

        try:
            value = float(value)

            if not math.isfinite(value):
                print("Please enter a finite number.")
                continue

            if value < 0:
                print("Result cannot be negative.")
                continue

            return value

        except ValueError:
            print("Please enter a valid number.")


def get_result_date(order_date, default=None):
    from datetime import date

    if default is None:
        default = date.today().isoformat()

    while True:
        result_date = get_date(
            f"Result date [{default}]: ",
            default
        )

        if result_date < order_date:
            print("Result date cannot precede order date.")
            continue

        if result_date > date.today().isoformat():
            print("Result date cannot be in the future.")
            continue

        return result_date


def classify_result(value, reference_min, reference_max):
    if value < reference_min:
        return "Low"
    elif value > reference_max:
        return "High"
    else:
        return "Normal"


def record_result(conn):
    print("\n--- Record Laboratory Result ---")

    view_pending_results(conn)

    order_id = get_id("Order ID: ")
    test_id = get_id("Test ID: ")

    result = find_result(conn, order_id, test_id)

    if result is None:
        print("Laboratory test not found in this order.")
        return

    if result["result_value"] is not None:
        print("This test already has a result.")
        print("Use the update result option instead.")
        return

    print(f"Test: {result['test_name']}")
    print(f"Unit: {result['unit']}")
    print(
        f"Reference range: {result['reference_min']}"
        f" - {result['reference_max']}"
    )

    value = get_result_value("Result value: ")
    result_date = get_result_date(result["order_date"])

    try:
        with conn:
            conn.execute("""
                UPDATE TestResults
                SET result_value = ?,
                    result_date = ?
                WHERE order_id = ?
                    AND test_id = ?
            """, (value, result_date, order_id, test_id))

        status = classify_result(
            value,
            result["reference_min"],
            result["reference_max"]
        )

        print("Laboratory result recorded successfully.")
        print(f"Result: {value} {result['unit']}")
        print(f"Status: {status}")

    except sqlite3.Error as e:
        print(f"Unable to record result: {e}")


def update_result(conn):
    print("\n--- Update Laboratory Result ---")

    order_id = get_id("Order ID: ")
    test_id = get_id("Test ID: ")

    result = find_result(conn, order_id, test_id)

    if result is None:
        print("Laboratory test not found in this order.")
        return

    if result["result_value"] is None:
        print("This test does not have a completed result.")
        print("Use the record result option instead.")
        return

    print(f"Test: {result['test_name']}")
    print(f"Unit: {result['unit']}")
    print("Press Enter to keep the current value.")

    value = get_result_value(
        f"Result value [{result['result_value']}]: ",
        result["result_value"]
    )

    result_date = get_result_date(
        result["order_date"],
        result["result_date"]
    )

    try:
        with conn:
            conn.execute("""
                UPDATE TestResults
                SET result_value = ?,
                    result_date = ?
                WHERE order_id = ?
                    AND test_id = ?
            """, (value, result_date, order_id, test_id))

        status = classify_result(
            value,
            result["reference_min"],
            result["reference_max"]
        )

        print("Laboratory result updated successfully.")
        print(f"Result: {value} {result['unit']}")
        print(f"Status: {status}")

    except sqlite3.Error as e:
        print(f"Unable to update result: {e}")


def clear_result(conn):
    print("\n--- Clear Laboratory Result ---")

    order_id = get_id("Order ID: ")
    test_id = get_id("Test ID: ")

    result = find_result(conn, order_id, test_id)

    if result is None:
        print("Laboratory test not found in this order.")
        return

    if result["result_value"] is None:
        print("This test is already pending.")
        return

    print(f"Test: {result['test_name']}")
    print(f"Current result: {result['result_value']}")
    print("This will return the test to pending status.")

    confirm = input("Confirm clearing result (y/n): ").strip().lower()

    if confirm != "y":
        print("Operation cancelled.")
        return

    try:
        with conn:
            conn.execute("""
                UPDATE TestResults
                SET result_value = NULL,
                    result_date = NULL
                WHERE order_id = ?
                    AND test_id = ?
            """, (order_id, test_id))

        print("Laboratory result cleared successfully.")
        print("Test status: Pending")

    except sqlite3.Error as e:
        print(f"Unable to clear result: {e}")


def result_menu(conn):
    while True:
        print("\n========================================")
        print("          RESULT MANAGEMENT")
        print("========================================")
        print("1. View pending laboratory tests")
        print("2. Record laboratory result")
        print("3. View completed laboratory results")
        print("4. Update laboratory result")
        print("5. Clear laboratory result")
        print("6. Return to main menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            view_pending_results(conn)

        elif choice == "2":
            record_result(conn)

        elif choice == "3":
            view_completed_results(conn)

        elif choice == "4":
            update_result(conn)

        elif choice == "5":
            clear_result(conn)

        elif choice == "6":
            break

        else:
            print("Invalid choice. Please enter 1-6.")
def display_report(cursor):
    headers = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

    if not rows:
        print("\nNo records found.")
        return

    rows = [
        ["-" if value is None else str(value) for value in row]
        for row in rows
    ]

    widths = [
        max(len(headers[i]), max(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]

    print()
    print(" | ".join(
        headers[i].ljust(widths[i])
        for i in range(len(headers))
    ))

    print("-+-".join("-" * width for width in widths))

    for row in rows:
        print(" | ".join(
            row[i].ljust(widths[i])
            for i in range(len(headers))
        ))

    print(f"\nTotal records: {len(rows)}")


def report_patient_search(conn):
    print("\n--- Search Patients by Name ---")

    name = input("Enter patient name: ").strip()

    if not name:
        print("Please enter a name.")
        return

    cursor = conn.execute("""
        SELECT patient_id, first_name, last_name,
               date_of_birth, phone
        FROM Patients
        WHERE first_name || ' ' || last_name LIKE ?
        ORDER BY last_name, first_name
    """, (f"%{name}%",))

    display_report(cursor)


def report_patient_history(conn):
    print("\n--- Patient Laboratory History ---")

    patient_id = input("Patient ID: ").strip()

    patient = conn.execute("""
        SELECT first_name, last_name
        FROM Patients
        WHERE patient_id = ?
    """, (patient_id,)).fetchone()

    if patient is None:
        print("Patient not found.")
        return

    print(f"\nPatient: {patient[0]} {patient[1]}")

    cursor = conn.execute("""
        SELECT o.order_id,
               o.order_date,
               l.test_name,
               r.result_value,
               l.unit,
               r.result_date,
               CASE
                   WHEN r.result_value IS NULL THEN 'Pending'
                   WHEN r.result_value < l.reference_min THEN 'Low'
                   WHEN r.result_value > l.reference_max THEN 'High'
                   ELSE 'Normal'
               END AS status
        FROM TestOrders o
        JOIN TestResults r ON o.order_id = r.order_id
        JOIN LabTests l ON r.test_id = l.test_id
        WHERE o.patient_id = ?
        ORDER BY o.order_date DESC, o.order_id, l.test_name
    """, (patient_id,))

    display_report(cursor)


def report_abnormal_results(conn):
    print("\n--- Abnormal Laboratory Results ---")

    cursor = conn.execute("""
        SELECT o.order_id,
               p.first_name || ' ' || p.last_name AS patient,
               l.test_name,
               r.result_value,
               l.unit,
               l.reference_min,
               l.reference_max,
               CASE
                   WHEN r.result_value < l.reference_min THEN 'Low'
                   ELSE 'High'
               END AS status,
               r.result_date
        FROM TestResults r
        JOIN LabTests l ON r.test_id = l.test_id
        JOIN TestOrders o ON r.order_id = o.order_id
        JOIN Patients p ON o.patient_id = p.patient_id
        WHERE r.result_value < l.reference_min
           OR r.result_value > l.reference_max
        ORDER BY r.result_date DESC, o.order_id, l.test_name
    """)

    display_report(cursor)


def report_orders_by_date(conn):
    from datetime import date

    print("\n--- Search Orders by Date Range ---")

    start = input("Start date (YYYY-MM-DD): ").strip()
    end = input("End date (YYYY-MM-DD): ").strip()

    try:
        start_date = date.fromisoformat(start)
        end_date = date.fromisoformat(end)
    except ValueError:
        print("Invalid date. Use YYYY-MM-DD.")
        return

    if start_date > end_date:
        print("Start date cannot be later than end date.")
        return

    cursor = conn.execute("""
        SELECT o.order_id,
               p.first_name || ' ' || p.last_name AS patient,
               t.first_name || ' ' || t.last_name AS technician,
               o.order_date,
               COUNT(r.test_id) AS total_tests,
               COUNT(r.result_value) AS completed_tests
        FROM TestOrders o
        JOIN Patients p ON o.patient_id = p.patient_id
        JOIN Technicians t
            ON o.technician_id = t.technician_id
        LEFT JOIN TestResults r ON o.order_id = r.order_id
        WHERE o.order_date BETWEEN ? AND ?
        GROUP BY o.order_id
        ORDER BY o.order_date, o.order_id
    """, (start_date.isoformat(), end_date.isoformat()))

    display_report(cursor)


def report_test_statistics(conn):
    print("\n--- Laboratory Test Statistics ---")

    cursor = conn.execute("""
        SELECT l.test_name,
               l.unit,
               COUNT(r.test_id) AS ordered,
               COUNT(r.result_value) AS completed,
               COUNT(r.test_id) - COUNT(r.result_value) AS pending,
               ROUND(AVG(r.result_value), 2) AS average,
               MIN(r.result_value) AS minimum,
               MAX(r.result_value) AS maximum
        FROM LabTests l
        LEFT JOIN TestResults r ON l.test_id = r.test_id
        GROUP BY l.test_id
        ORDER BY l.test_name
    """)

    display_report(cursor)


def report_technician_workload(conn):
    print("\n--- Technician Workload Report ---")

    cursor = conn.execute("""
        SELECT t.technician_id,
               t.first_name || ' ' || t.last_name AS technician,
               t.specialization,
               COUNT(DISTINCT o.order_id) AS total_orders,
               COUNT(r.test_id) AS total_tests,
               COUNT(r.result_value) AS completed,
               COUNT(r.test_id) - COUNT(r.result_value) AS pending
        FROM Technicians t
        LEFT JOIN TestOrders o
            ON t.technician_id = o.technician_id
        LEFT JOIN TestResults r
            ON o.order_id = r.order_id
        GROUP BY t.technician_id
        ORDER BY total_orders DESC, t.technician_id
    """)

    display_report(cursor)


def report_laboratory_summary(conn):
    print("\n--- Laboratory Summary Report ---")

    cursor = conn.execute("""
        SELECT 'Registered patients' AS metric,
               COUNT(*) AS total
        FROM Patients

        UNION ALL

        SELECT 'Registered technicians', COUNT(*)
        FROM Technicians

        UNION ALL

        SELECT 'Available laboratory tests', COUNT(*)
        FROM LabTests

        UNION ALL

        SELECT 'Total test orders', COUNT(*)
        FROM TestOrders

        UNION ALL

        SELECT 'Total requested tests', COUNT(*)
        FROM TestResults

        UNION ALL

        SELECT 'Completed results', COUNT(result_value)
        FROM TestResults

        UNION ALL

        SELECT 'Pending results', COUNT(*)
        FROM TestResults
        WHERE result_value IS NULL

        UNION ALL

        SELECT 'Low results', COUNT(*)
        FROM TestResults r
        JOIN LabTests l ON r.test_id = l.test_id
        WHERE r.result_value < l.reference_min

        UNION ALL

        SELECT 'Normal results', COUNT(*)
        FROM TestResults r
        JOIN LabTests l ON r.test_id = l.test_id
        WHERE r.result_value BETWEEN
              l.reference_min AND l.reference_max

        UNION ALL

        SELECT 'High results', COUNT(*)
        FROM TestResults r
        JOIN LabTests l ON r.test_id = l.test_id
        WHERE r.result_value > l.reference_max
    """)

    display_report(cursor)
# ========================================
# SEARCH AND REPORTS
# ========================================

def report_menu(conn):
    while True:
        print("\n========================================")
        print("          SEARCH AND REPORTS")
        print("========================================")
        print("1. Search patients by name")
        print("2. View patient laboratory history")
        print("3. View abnormal laboratory results")
        print("4. Search orders by date range")
        print("5. Laboratory test statistics")
        print("6. Technician workload report")
        print("7. Laboratory summary report")
        print("8. Return to main menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            report_patient_search(conn)

        elif choice == "2":
            report_patient_history(conn)

        elif choice == "3":
            report_abnormal_results(conn)

        elif choice == "4":
            report_orders_by_date(conn)

        elif choice == "5":
            report_test_statistics(conn)

        elif choice == "6":
            report_technician_workload(conn)

        elif choice == "7":
            report_laboratory_summary(conn)

        elif choice == "8":
            break

        else:
            print("\nInvalid choice. Please enter 1-8.")
# Main application menu
def main():
    conn = connect_db()

    try:
        while True:
            print("\n" + "=" * 48)
            print("     LABTRACK - LABORATORY MANAGEMENT SYSTEM")
            print("=" * 48)

            print("1. Patient management")
            print("2. Technician management")
            print("3. Laboratory test management")
            print("4. Test order management")
            print("5. Result management")
            print("6. Search and reports")
            print("7. Exit")

            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                patient_menu(conn)

            elif choice == "2":
                 technician_menu(conn)

            elif choice == "3":
                lab_test_menu(conn)

            elif choice == "4":
                test_order_menu(conn)

            elif choice == "5":
                result_menu(conn)

            elif choice == "6":
                report_menu(conn)

            elif choice == "7":
                print("\nThank you for using LabTrack.")
                break

            else:
                print("\nInvalid choice. Please enter 1-7.")

    finally:
        conn.close()


if __name__ == "__main__":
    main()