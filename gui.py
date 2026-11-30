
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="LabTrack",
    page_icon="🧪",
    layout="wide"
)

# Database connection
DB_PATH = Path(__file__).resolve().parent / "labtrack_gui.db"


def run_query(query, params=()):
    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    try:
        return pd.read_sql_query(
            query, conn, params=params
        )
    finally:
        conn.close()


def execute_query(query, params=()):
    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=rw",
        uri=True
    )

    try:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.execute(query, params)
        conn.commit()
        return cursor.rowcount

    except sqlite3.Error:
        conn.rollback()
        raise

    finally:
        conn.close()

def create_test_order(patient_id, technician_id, order_date, test_ids):
    if not test_ids:
        raise ValueError("Select at least one laboratory test.")

    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=rw",
        uri=True
    )

    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN")

        cursor = conn.execute(
            """
            INSERT INTO TestOrders
                (patient_id, technician_id, order_date)
            VALUES (?, ?, ?)
            """,
            (patient_id, technician_id, order_date)
        )

        order_id = cursor.lastrowid

        conn.executemany(
            """
            INSERT INTO TestResults
                (order_id, test_id, result_value, result_date)
            VALUES (?, ?, NULL, NULL)
            """,
            [(order_id, test_id) for test_id in test_ids]
        )

        conn.commit()
        return order_id

    except sqlite3.Error:
        conn.rollback()
        raise

    finally:
        conn.close()
# Sidebar
st.sidebar.title("🧪 LabTrack")
st.sidebar.caption("Laboratory Management System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Patients",
        "Technicians",
        "Laboratory Tests",
        "Test Orders",
        "Results",
        "Search and Reports"
    ]
)

st.sidebar.divider()
st.sidebar.caption("LabTrack | Version 1.0")


# Dashboard
if page == "Dashboard":

    st.title("Laboratory Dashboard")
    st.caption("Overview of laboratory activity")
    st.divider()

    # Retrieve statistics from the database
    patients = run_query(
        "SELECT COUNT(*) FROM Patients"
    ).iloc[0, 0]

    technicians = run_query(
        "SELECT COUNT(*) FROM Technicians"
    ).iloc[0, 0]

    tests = run_query(
        "SELECT COUNT(*) FROM LabTests"
    ).iloc[0, 0]

    orders = run_query(
        "SELECT COUNT(*) FROM TestOrders"
    ).iloc[0, 0]

    completed = run_query(
        """
        SELECT COUNT(*)
        FROM TestResults
        WHERE result_value IS NOT NULL
        """
    ).iloc[0, 0]

    pending = run_query(
        """
        SELECT COUNT(*)
        FROM TestResults
        WHERE result_value IS NULL
        """
    ).iloc[0, 0]

    # Display statistics
    col1, col2, col3 = st.columns(3)

    col1.metric("Registered Patients", patients, border=True)
    col2.metric("Laboratory Technicians", technicians, border=True)
    col3.metric("Available Lab Tests", tests, border=True)

    col4, col5, col6 = st.columns(3)

    col4.metric("Total Test Orders", orders, border=True)
    col5.metric("Completed Results", completed, border=True)
    col6.metric("Pending Results", pending, border=True)

    st.divider()

    # Test completion rate
    st.subheader("Test Completion Status")

    total = completed + pending

    completion_rate = (
        completed / total if total > 0 else 0
    )

    st.progress(
        float(completion_rate),
        text=f"{completion_rate:.1%} of tests completed"
    )

    # Completion chart
    status_data = pd.DataFrame({
        "Status": ["Completed", "Pending"],
        "Number of Tests": [completed, pending]
    })

    st.bar_chart(
        status_data,
        x="Status",
        y="Number of Tests"
    )

    st.divider()

    # Pending laboratory tests
    st.subheader("Pending Laboratory Tests")

    pending_tests = run_query(
        """
        SELECT
            TestOrders.order_id AS "Order ID",
            Patients.first_name || ' ' ||
                Patients.last_name AS "Patient",
            LabTests.test_name AS "Laboratory Test",
            TestOrders.order_date AS "Order Date"
        FROM TestResults
        JOIN TestOrders
            ON TestResults.order_id = TestOrders.order_id
        JOIN Patients
            ON TestOrders.patient_id = Patients.patient_id
        JOIN LabTests
            ON TestResults.test_id = LabTests.test_id
        WHERE TestResults.result_value IS NULL
        ORDER BY TestOrders.order_date,
                 TestOrders.order_id,
                 LabTests.test_name
        """
    )

    if pending_tests.empty:
        st.success("There are no pending laboratory tests.")
    else:
        st.dataframe(
            pending_tests,
            hide_index=True,
            use_container_width=True
        )



# Patient management
elif page == "Patients":

    st.title("Patient Management")
    st.caption("View and manage registered patients")
    st.divider()

    # Patient registration
    with st.expander("Add New Patient"):

        with st.form("add_patient_form", clear_on_submit=True):

            col1, col2 = st.columns(2)

            first_name = col1.text_input("First Name")
            last_name = col2.text_input("Last Name")

            dob = st.date_input(
                "Date of Birth",
                value=None,
                min_value=pd.Timestamp("1900-01-01").date(),
                max_value=pd.Timestamp.today().date()
            )

            phone = st.text_input("Phone Number (optional)")

            submitted = st.form_submit_button(
                "Register Patient",
                type="primary"
            )

            if submitted:

                if not first_name.strip() or not last_name.strip():
                    st.error("First and last names are required.")

                elif dob is None:
                    st.error("Date of birth is required.")

                else:
                    try:
                        execute_query(
                            """
                            INSERT INTO Patients
                            (first_name, last_name,
                             date_of_birth, phone)
                            VALUES (?, ?, ?, ?)
                            """,
                            (
                                first_name.strip(),
                                last_name.strip(),
                                dob.isoformat(),
                                phone.strip() or None
                            )
                        )

                        st.success("Patient registered successfully.")

                    except sqlite3.Error as e:
                        st.error(f"Unable to register patient: {e}")

    # Update existing patient
    with st.expander("Update Existing Patient"):

        all_patients = run_query(
            """
            SELECT *
            FROM Patients
            ORDER BY patient_id
            """
        )

        if all_patients.empty:
            st.info("No patients available to update.")

        else:
            patient_options = {
                int(row["patient_id"]):
                f'{row["patient_id"]} - '
                f'{row["first_name"]} {row["last_name"]}'
                for _, row in all_patients.iterrows()
            }

            selected_id = st.selectbox(
                "Select Patient",
                options=list(patient_options.keys()),
                format_func=lambda x: patient_options[x],
                key="update_patient_select"
            )

            selected_patient = all_patients[
                all_patients["patient_id"] == selected_id
            ].iloc[0]

            with st.form(f"update_patient_{selected_id}"):

                col1, col2 = st.columns(2)

                new_first = col1.text_input(
                    "First Name",
                    value=selected_patient["first_name"]
                )

                new_last = col2.text_input(
                    "Last Name",
                    value=selected_patient["last_name"]
                )

                new_dob = st.date_input(
                    "Date of Birth",
                    value=pd.to_datetime(
                        selected_patient["date_of_birth"]
                    ).date(),
                    min_value=pd.Timestamp("1900-01-01").date(),
                    max_value=pd.Timestamp.today().date()
                )

                new_phone = st.text_input(
                    "Phone Number (optional)",
                    value=selected_patient["phone"] or ""
                )

                update_submitted = st.form_submit_button(
                    "Save Changes",
                    type="primary"
                )

                if update_submitted:

                    if not new_first.strip() or not new_last.strip():
                        st.error(
                            "First and last names are required."
                        )

                    elif new_dob is None:
                        st.error("Date of birth is required.")

                    else:
                        try:
                            affected = execute_query(
                                """
                                UPDATE Patients
                                SET first_name = ?,
                                    last_name = ?,
                                    date_of_birth = ?,
                                    phone = ?
                                WHERE patient_id = ?
                                """,
                                (
                                    new_first.strip(),
                                    new_last.strip(),
                                    new_dob.isoformat(),
                                    new_phone.strip() or None,
                                    selected_id
                                )
                            )

                            if affected == 1:
                                st.success(
                                    "Patient updated successfully."
                                )
                            else:
                                st.warning("Patient not found.")

                        except sqlite3.Error as e:
                            st.error(
                                f"Unable to update patient: {e}"
                            )

    # Delete existing patient
    with st.expander("Delete Existing Patient"):

        delete_patients = run_query(
            """
            SELECT patient_id, first_name, last_name
            FROM Patients
            ORDER BY patient_id
            """
        )

        if delete_patients.empty:
            st.info("No patients available to delete.")

        else:
            delete_options = {
                int(row["patient_id"]):
                f'{row["patient_id"]} - '
                f'{row["first_name"]} {row["last_name"]}'
                for _, row in delete_patients.iterrows()
            }

            delete_id = st.selectbox(
                "Select Patient to Delete",
                options=list(delete_options.keys()),
                format_func=lambda x: delete_options[x],
                index=None,
                placeholder="Choose a patient...",
                key="delete_patient_select"
            )

            if delete_id is not None:

                order_count = run_query(
                    """
                    SELECT COUNT(*)
                    FROM TestOrders
                    WHERE patient_id = ?
                    """,
                    (delete_id,)
                ).iloc[0, 0]

                if order_count > 0:

                    st.warning(
                        f"This patient has {order_count} "
                        "existing laboratory order(s) and "
                        "cannot be deleted."
                    )

                else:

                    st.warning(
                        "Deleting this patient is permanent."
                    )

                    with st.form(f"delete_patient_{delete_id}"):

                        confirmed = st.checkbox(
                            "I confirm that I want to delete "
                            "this patient."
                        )

                        delete_submitted = st.form_submit_button(
                            "Delete Patient"
                        )

                        if delete_submitted:

                            if not confirmed:
                                st.error(
                                    "Please confirm the deletion."
                                )

                            else:
                                try:
                                    affected = execute_query(
                                        """
                                        DELETE FROM Patients
                                        WHERE patient_id = ?
                                        """,
                                        (delete_id,)
                                    )

                                    if affected == 1:
                                        st.session_state[
                                            "patient_delete_success"
                                        ] = True
                                        st.rerun()

                                    else:
                                        st.warning(
                                            "Patient not found."
                                        )

                                except sqlite3.IntegrityError:
                                    st.error(
                                        "Cannot delete patient "
                                        "with existing orders."
                                    )

                                except sqlite3.Error as e:
                                    st.error(
                                        f"Unable to delete patient: {e}"
                                    )

    if st.session_state.pop("patient_delete_success", False):
        st.success("Patient deleted successfully.")

    st.divider()

    # Search field
    search = st.text_input(
        "Search patients",
        placeholder="Enter a patient name..."
    )

    # Retrieve matching patients
    patients_data = run_query(
        """
        SELECT
            patient_id AS "Patient ID",
            first_name AS "First Name",
            last_name AS "Last Name",
            date_of_birth AS "Date of Birth",
            phone AS "Phone Number"
        FROM Patients
        WHERE first_name || ' ' || last_name LIKE ?
        ORDER BY patient_id
        """,
        (f"%{search.strip()}%",)
    )

    st.caption(f"{len(patients_data)} patient(s) found")

    if patients_data.empty:
        st.warning("No matching patients found.")
    else:
        st.dataframe(
            patients_data,
            hide_index=True,
            width="stretch"
        )



# Technician management
elif page == "Technicians":

    st.title("Technician Management")
    st.caption("View and manage laboratory technicians")
    st.divider()

    # Register technician
    with st.expander("Add New Technician"):

        with st.form("add_technician_form"):

            col1, col2 = st.columns(2)

            first_name = col1.text_input("First Name")
            last_name = col2.text_input("Last Name")

            email = st.text_input("Email Address")
            specialization = st.text_input("Specialization")

            submitted = st.form_submit_button(
                "Register Technician",
                type="primary"
            )

            if submitted:

                if not all([
                    first_name.strip(),
                    last_name.strip(),
                    email.strip(),
                    specialization.strip()
                ]):
                    st.error("All fields are required.")

                elif (
                    email.count("@") != 1
                    or not email.split("@")[0].strip()
                    or "." not in email.split("@")[1]
                    or any(c.isspace() for c in email)
                ):
                    st.error("Enter a valid email address.")

                else:
                    try:
                        execute_query(
                            """
                            INSERT INTO Technicians
                            (first_name, last_name,
                             email, specialization)
                            VALUES (?, ?, ?, ?)
                            """,
                            (
                                first_name.strip(),
                                last_name.strip(),
                                email.strip().lower(),
                                specialization.strip()
                            )
                        )

                        st.success(
                            "Technician registered successfully."
                        )

                    except sqlite3.IntegrityError:
                        st.error(
                            "This email address is already registered."
                        )

                    except sqlite3.Error as e:
                        st.error(
                            f"Unable to register technician: {e}"
                        )

    # Update existing technician
    with st.expander("Update Existing Technician"):

        technicians = run_query(
            """
            SELECT technician_id, first_name, last_name,
                   email, specialization
            FROM Technicians
            ORDER BY technician_id
            """
        )

        if technicians.empty:
            st.info("No technicians available.")

        else:
            technician_options = {
                row["technician_id"]:
                f'{row["technician_id"]} - '
                f'{row["first_name"]} {row["last_name"]}'
                for _, row in technicians.iterrows()
            }

            selected_id = st.selectbox(
                "Select Technician",
                options=list(technician_options.keys()),
                format_func=lambda x: technician_options[x],
                key="update_technician_select"
            )

            selected = technicians[
                technicians["technician_id"] == selected_id
            ].iloc[0]

            with st.form(f"update_technician_{selected_id}"):

                col1, col2 = st.columns(2)

                new_first = col1.text_input(
                    "First Name",
                    value=selected["first_name"]
                )

                new_last = col2.text_input(
                    "Last Name",
                    value=selected["last_name"]
                )

                new_email = st.text_input(
                    "Email Address",
                    value=selected["email"]
                )

                new_specialization = st.text_input(
                    "Specialization",
                    value=selected["specialization"]
                )

                submitted = st.form_submit_button(
                    "Save Changes",
                    type="primary"
                )

                if submitted:

                    if not all([
                        new_first.strip(),
                        new_last.strip(),
                        new_email.strip(),
                        new_specialization.strip()
                    ]):
                        st.error("All fields are required.")

                    elif (
                        new_email.count("@") != 1
                        or not new_email.split("@")[0].strip()
                        or "." not in new_email.split("@")[1]
                        or any(c.isspace() for c in new_email)
                    ):
                        st.error("Enter a valid email address.")

                    else:
                        try:
                            execute_query(
                                """
                                UPDATE Technicians
                                SET first_name = ?,
                                    last_name = ?,
                                    email = ?,
                                    specialization = ?
                                WHERE technician_id = ?
                                """,
                                (
                                    new_first.strip(),
                                    new_last.strip(),
                                    new_email.strip().lower(),
                                    new_specialization.strip(),
                                    int(selected_id)
                                )
                            )

                            st.success(
                                "Technician updated successfully."
                            )

                        except sqlite3.IntegrityError:
                            st.error(
                                "This email address is already registered."
                            )

                        except sqlite3.Error as e:
                            st.error(f"Unable to update technician: {e}")


    # Delete existing technician
    with st.expander("Delete Existing Technician"):

        technicians = run_query(
            """
            SELECT technician_id, first_name, last_name
            FROM Technicians
            ORDER BY technician_id
            """
        )

        if technicians.empty:
            st.info("No technicians available.")

        else:
            technician_options = {
                row["technician_id"]:
                f'{row["technician_id"]} - '
                f'{row["first_name"]} {row["last_name"]}'
                for _, row in technicians.iterrows()
            }

            delete_id = st.selectbox(
                "Select Technician to Delete",
                options=list(technician_options.keys()),
                format_func=lambda x: technician_options[x],
                index=None,
                placeholder="Choose a technician...",
                key="delete_technician_select"
            )

            if delete_id is not None:

                order_count = run_query(
                    """
                    SELECT COUNT(*) AS total
                    FROM TestOrders
                    WHERE technician_id = ?
                    """,
                    (int(delete_id),)
                ).iloc[0]["total"]

                if order_count > 0:
                    st.warning(
                        f"This technician has {order_count} "
                        "existing laboratory order(s) "
                        "and cannot be deleted."
                    )

                else:
                    st.warning(
                        "Deleting this technician is permanent."
                    )

                    with st.form(f"delete_technician_{delete_id}"):

                        confirmed = st.checkbox(
                            "I confirm that I want to delete "
                            "this technician."
                        )

                        submitted = st.form_submit_button(
                            "Delete Technician"
                        )

                        if submitted:

                            if not confirmed:
                                st.error(
                                    "Please confirm the deletion."
                                )

                            else:
                                try:
                                    execute_query(
                                        """
                                        DELETE FROM Technicians
                                        WHERE technician_id = ?
                                        """,
                                        (int(delete_id),)
                                    )

                                    st.session_state[
                                        "technician_deleted"
                                    ] = True

                                    st.rerun()

                                except sqlite3.IntegrityError:
                                    st.error(
                                        "This technician has "
                                        "associated records and "
                                        "cannot be deleted."
                                    )

                                except sqlite3.Error as e:
                                    st.error(
                                        f"Unable to delete technician: {e}"
                                    )

    if st.session_state.pop("technician_deleted", False):
        st.success("Technician deleted successfully.")


    st.divider()

    # Search technicians
    search = st.text_input(
        "Search technicians",
        placeholder="Search by name, email or specialization..."
    )

    search_term = f"%{search.strip()}%"

    technicians_data = run_query(
        """
        SELECT
            technician_id AS "Technician ID",
            first_name AS "First Name",
            last_name AS "Last Name",
            email AS "Email Address",
            specialization AS "Specialization"
        FROM Technicians
        WHERE first_name || ' ' || last_name LIKE ?
           OR email LIKE ?
           OR specialization LIKE ?
        ORDER BY technician_id
        """,
        (search_term, search_term, search_term)
    )

    st.caption(
        f"{len(technicians_data)} technician(s) found"
    )

    if technicians_data.empty:
        st.warning("No matching technicians found.")

    else:
        st.dataframe(
            technicians_data,
            hide_index=True,
            width="stretch"
        )


# Laboratory test management
elif page == "Laboratory Tests":

    st.title("Laboratory Test Management")
    st.caption("View and manage available laboratory tests")

    st.divider()

    with st.expander("Add New Laboratory Test"):

        with st.form("add_lab_test_form"):

            test_name = st.text_input("Test Name")
            category = st.text_input("Category")
            unit = st.text_input("Unit")

            col1, col2 = st.columns(2)

            with col1:
                reference_min = st.number_input(
                    "Reference Minimum",
                    value=None,
                    format="%.4f"
                )

            with col2:
                reference_max = st.number_input(
                    "Reference Maximum",
                    value=None,
                    format="%.4f"
                )

            submitted = st.form_submit_button(
                "Register Laboratory Test",
                type="primary"
            )

            if submitted:

                if not all([
                    test_name.strip(),
                    category.strip(),
                    unit.strip()
                ]):
                    st.error("All text fields are required.")

                elif reference_min is None or reference_max is None:
                    st.error("Both reference values are required.")

                elif reference_min > reference_max:
                    st.error(
                        "Reference minimum cannot exceed "
                        "reference maximum."
                    )

                else:
                    try:
                        execute_query(
                            """
                            INSERT INTO LabTests (
                                test_name,
                                category,
                                unit,
                                reference_min,
                                reference_max
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                test_name.strip(),
                                category.strip(),
                                unit.strip(),
                                reference_min,
                                reference_max
                            )
                        )

                        st.success(
                            "Laboratory test registered successfully."
                        )

                    except sqlite3.IntegrityError:
                        st.error(
                            "Unable to register test. "
                            "The test name may already exist."
                        )

                    except sqlite3.Error as e:
                        st.error(f"Database error: {e}")

    st.divider()

    # Update existing laboratory test
    with st.expander("Update Existing Laboratory Test"):

        available_tests = run_query(
            """
            SELECT test_id, test_name, category, unit,
                   reference_min, reference_max
            FROM LabTests
            ORDER BY test_id
            """
        )

        if available_tests.empty:
            st.info("No laboratory tests available.")

        else:
            test_options = {
                int(row["test_id"]):
                f'{row["test_id"]} - {row["test_name"]}'
                for _, row in available_tests.iterrows()
            }

            selected_test = st.selectbox(
                "Select Laboratory Test",
                options=list(test_options.keys()),
                format_func=lambda x: test_options[x],
                key="update_lab_test_select"
            )

            current_test = available_tests[
                available_tests["test_id"] == selected_test
            ].iloc[0]

            with st.form(f"update_lab_test_{selected_test}"):

                updated_name = st.text_input(
                    "Test Name",
                    value=str(current_test["test_name"])
                )

                updated_category = st.text_input(
                    "Category",
                    value=str(current_test["category"])
                )

                updated_unit = st.text_input(
                    "Unit",
                    value=str(current_test["unit"])
                )

                col1, col2 = st.columns(2)

                with col1:
                    updated_min = st.number_input(
                        "Reference Minimum",
                        value=float(current_test["reference_min"]),
                        format="%.4f"
                    )

                with col2:
                    updated_max = st.number_input(
                        "Reference Maximum",
                        value=float(current_test["reference_max"]),
                        format="%.4f"
                    )

                save_test = st.form_submit_button(
                    "Save Changes",
                    type="primary"
                )

                if save_test:

                    if not all([
                        updated_name.strip(),
                        updated_category.strip(),
                        updated_unit.strip()
                    ]):
                        st.error("All text fields are required.")

                    elif updated_min is None or updated_max is None:
                        st.error("Both reference values are required.")

                    elif updated_min > updated_max:
                        st.error(
                            "Reference minimum cannot exceed "
                            "reference maximum."
                        )

                    else:
                        try:
                            execute_query(
                                """
                                UPDATE LabTests
                                SET test_name = ?,
                                    category = ?,
                                    unit = ?,
                                    reference_min = ?,
                                    reference_max = ?
                                WHERE test_id = ?
                                """,
                                (
                                    updated_name.strip(),
                                    updated_category.strip(),
                                    updated_unit.strip(),
                                    updated_min,
                                    updated_max,
                                    selected_test
                                )
                            )

                            st.session_state["lab_test_updated"] = True
                            st.rerun()

                        except sqlite3.IntegrityError:
                            st.error(
                                "Unable to update test. "
                                "The test name may already exist."
                            )

                        except sqlite3.Error as e:
                            st.error(f"Database error: {e}")

    if st.session_state.pop("lab_test_updated", False):
        st.success("Laboratory test updated successfully.")

    st.divider()
    # Delete existing laboratory test
    with st.expander("Delete Existing Laboratory Test"):

        deletable_tests = run_query(
            """
            SELECT test_id, test_name
            FROM LabTests
            ORDER BY test_id
            """
        )

        if deletable_tests.empty:
            st.info("No laboratory tests available.")

        else:
            delete_options = {
                int(row["test_id"]):
                f'{row["test_id"]} - {row["test_name"]}'
                for _, row in deletable_tests.iterrows()
            }

            delete_test_id = st.selectbox(
                "Select Laboratory Test to Delete",
                options=list(delete_options.keys()),
                format_func=lambda x: delete_options[x],
                index=None,
                placeholder="Choose a laboratory test...",
                key="delete_lab_test_select"
            )

            if delete_test_id is not None:

                linked_results = run_query(
                    """
                    SELECT COUNT(*) AS total
                    FROM TestResults
                    WHERE test_id = ?
                    """,
                    (delete_test_id,)
                )

                linked_count = int(
                    linked_results.iloc[0]["total"]
                )

                if linked_count > 0:
                    st.warning(
                        f"This laboratory test has "
                        f"{linked_count} associated order "
                        f"record(s) and cannot be deleted."
                    )

                else:
                    st.warning(
                        "Deleting this laboratory test is permanent."
                    )

                    with st.form(
                        f"delete_lab_test_{delete_test_id}"
                    ):

                        confirm_delete = st.checkbox(
                            "I confirm that I want to delete "
                            "this laboratory test."
                        )

                        delete_button = st.form_submit_button(
                            "Delete Laboratory Test"
                        )

                        if delete_button:

                            if not confirm_delete:
                                st.error(
                                    "Please confirm the deletion."
                                )

                            else:
                                try:
                                    execute_query(
                                        """
                                        DELETE FROM LabTests
                                        WHERE test_id = ?
                                        """,
                                        (delete_test_id,)
                                    )

                                    st.session_state[
                                        "lab_test_deleted"
                                    ] = True

                                    st.rerun()

                                except sqlite3.IntegrityError:
                                    st.error(
                                        "This laboratory test has "
                                        "associated records and "
                                        "cannot be deleted."
                                    )

                                except sqlite3.Error as e:
                                    st.error(
                                        f"Database error: {e}"
                                    )

    if st.session_state.pop("lab_test_deleted", False):
        st.success("Laboratory test deleted successfully.")

    st.divider()
    search = st.text_input(
        "Search laboratory tests",
        placeholder="Search by test name or category..."
    )

    search_term = f"%{search.strip()}%"

    tests_data = run_query(
        """
        SELECT
            test_id AS "Test ID",
            test_name AS "Test Name",
            category AS "Category",
            unit AS "Unit",
            reference_min AS "Reference Minimum",
            reference_max AS "Reference Maximum"
        FROM LabTests
        WHERE test_name LIKE ?
           OR category LIKE ?
        ORDER BY test_id
        """,
        (search_term, search_term)
    )

    st.caption(f"{len(tests_data)} laboratory test(s) found")

    if tests_data.empty:
        st.warning("No matching laboratory tests found.")
    else:
        st.dataframe(
            tests_data,
            hide_index=True,
            width="stretch"
        )


# Test order management
elif page == "Test Orders":

    st.title("Test Order Management")
    st.caption("View and manage laboratory test orders")

    st.divider()

     # Register new test order
    with st.expander("Create New Test Order"):

        patient_options = run_query(
            """
            SELECT patient_id,
                   first_name || ' ' || last_name AS name
            FROM Patients
            ORDER BY last_name, first_name
            """
        )

        technician_options = run_query(
            """
            SELECT technician_id,
                   first_name || ' ' || last_name AS name
            FROM Technicians
            ORDER BY last_name, first_name
            """
        )

        test_options = run_query(
            """
            SELECT test_id, test_name
            FROM LabTests
            ORDER BY test_name
            """
        )

        patient_labels = {
            int(row.patient_id): f"{row.patient_id} - {row.name}"
            for row in patient_options.itertuples()
        }

        technician_labels = {
            int(row.technician_id): f"{row.technician_id} - {row.name}"
            for row in technician_options.itertuples()
        }

        test_labels = {
            int(row.test_id): row.test_name
            for row in test_options.itertuples()
        }

        with st.form("create_order_form"):

            patient_id = st.selectbox(
                "Select Patient",
                options=list(patient_labels),
                format_func=lambda x: patient_labels[x],
                index=None
            )

            technician_id = st.selectbox(
                "Assign Technician",
                options=list(technician_labels),
                format_func=lambda x: technician_labels[x],
                index=None
            )

            order_date = st.date_input("Order Date")

            selected_tests = st.multiselect(
                "Select Laboratory Tests",
                options=list(test_labels),
                format_func=lambda x: test_labels[x]
            )

            submitted = st.form_submit_button(
                "Create Test Order",
                type="primary"
            )

            if submitted:

                if patient_id is None:
                    st.error("Please select a patient.")

                elif technician_id is None:
                    st.error("Please select a technician.")

                elif order_date is None:
                    st.error("Please select an order date.")

                elif not selected_tests:
                    st.error("Select at least one laboratory test.")

                else:
                    try:
                        new_order_id = create_test_order(
                            patient_id,
                            technician_id,
                            order_date.isoformat(),
                            selected_tests
                        )

                        st.success(
                            f"Order #{new_order_id} created successfully "
                            f"with {len(selected_tests)} laboratory test(s)."
                        )

                    except (sqlite3.Error, ValueError) as e:
                        st.error(f"Unable to create order: {e}")

    st.divider()
    with st.expander("Update Existing Test Order"):

        order_options = run_query(
            """
            SELECT order_id, patient_id, technician_id, order_date
            FROM TestOrders
            ORDER BY order_id
            """
        )

        if order_options.empty:
            st.info("No test orders available to update.")

        else:
            selected_order = st.selectbox(
                "Select Test Order",
                options=order_options["order_id"].tolist(),
                format_func=lambda x: f"Order #{x}",
                key="update_order_select"
            )

            current_order = order_options[
                order_options["order_id"] == selected_order
            ].iloc[0]

            patient_options = run_query(
                """
                SELECT patient_id,
                       first_name || ' ' || last_name AS name
                FROM Patients
                ORDER BY patient_id
                """
            )

            technician_options = run_query(
                """
                SELECT technician_id,
                       first_name || ' ' || last_name AS name
                FROM Technicians
                ORDER BY technician_id
                """
            )

            patient_ids = patient_options["patient_id"].tolist()
            technician_ids = technician_options["technician_id"].tolist()

            patient_names = dict(zip(
                patient_options["patient_id"],
                patient_options["name"]
            ))

            technician_names = dict(zip(
                technician_options["technician_id"],
                technician_options["name"]
            ))

            with st.form(f"update_order_{selected_order}"):

                updated_patient = st.selectbox(
                    "Select Patient",
                    options=patient_ids,
                    index=patient_ids.index(
                        current_order["patient_id"]
                    ),
                    format_func=lambda x: f"{x} - {patient_names[x]}"
                )

                updated_technician = st.selectbox(
                    "Assign Technician",
                    options=technician_ids,
                    index=technician_ids.index(
                        current_order["technician_id"]
                    ),
                    format_func=lambda x: f"{x} - {technician_names[x]}"
                )

                updated_date = st.date_input(
                    "Order Date",
                    value=pd.to_datetime(
                        current_order["order_date"]
                    ).date()
                )

                save_order = st.form_submit_button(
                    "Save Changes",
                    type="primary"
                )

                if save_order:

                    if updated_date is None:
                        st.error("Please select an order date.")

                    else:
                        try:
                            execute_query(
                                """
                                UPDATE TestOrders
                                SET patient_id = ?,
                                    technician_id = ?,
                                    order_date = ?
                                WHERE order_id = ?
                                """,
                                (
                                    int(updated_patient),
                                    int(updated_technician),
                                    updated_date.isoformat(),
                                    int(selected_order)
                                )
                            )

                            st.session_state["order_updated"] = True
                            st.rerun()

                        except sqlite3.Error as e:
                            st.error(f"Unable to update order: {e}")

    if st.session_state.pop("order_updated", False):
        st.success("Test order updated successfully.")

    st.divider()
    with st.expander("Delete Test Order"):

        delete_orders = run_query(
            """
            SELECT
                TestOrders.order_id,
                Patients.first_name || ' ' ||
                Patients.last_name AS patient_name
            FROM TestOrders
            JOIN Patients
                ON TestOrders.patient_id = Patients.patient_id
            ORDER BY TestOrders.order_id
            """
        )

        if delete_orders.empty:
            st.info("No test orders available to delete.")

        else:
            delete_labels = {
                int(row["order_id"]):
                f'{row["order_id"]} - {row["patient_name"]}'
                for _, row in delete_orders.iterrows()
            }

            delete_order_id = st.selectbox(
                "Select Test Order to Delete",
                options=list(delete_labels.keys()),
                format_func=lambda x: delete_labels[x],
                key="delete_order_select"
            )

            associated_results = run_query(
                """
                SELECT COUNT(*) AS total
                FROM TestResults
                WHERE order_id = ?
                """,
                (int(delete_order_id),)
            ).iloc[0, 0]

            st.warning(
                f"Deleting this order will also delete "
                f"{associated_results} associated test result(s). "
                "This action cannot be undone."
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this order",
                key=f"confirm_delete_order_{delete_order_id}"
            )

            if st.button(
                "Delete Test Order",
                disabled=not confirm_delete,
                key="delete_order_button"
            ):
                try:
                    execute_query(
                        """
                        DELETE FROM TestOrders
                        WHERE order_id = ?
                        """,
                        (int(delete_order_id),)
                    )

                    st.session_state["order_deleted"] = True
                    st.rerun()

                except sqlite3.Error as e:
                    st.error(f"Unable to delete order: {e}")

    if st.session_state.pop("order_deleted", False):
        st.success("Test order deleted successfully.")

    st.divider()
    search = st.text_input(
    "Search test orders",
        placeholder="Search by order ID, patient or technician..."
    )

    search_term = f"%{search.strip()}%"

    orders_data = run_query(
        """
        SELECT
            TestOrders.order_id AS "Order ID",
            Patients.first_name || ' ' ||
                Patients.last_name AS "Patient",
            Technicians.first_name || ' ' ||
                Technicians.last_name AS "Technician",
            TestOrders.order_date AS "Order Date",
            COUNT(TestResults.test_id) AS "Total Tests",
            COUNT(TestResults.result_value) AS "Completed",
            COUNT(TestResults.test_id) -
                COUNT(TestResults.result_value) AS "Pending"
        FROM TestOrders
        JOIN Patients
            ON TestOrders.patient_id = Patients.patient_id
        JOIN Technicians
            ON TestOrders.technician_id = Technicians.technician_id
        LEFT JOIN TestResults
            ON TestOrders.order_id = TestResults.order_id
        WHERE
            CAST(TestOrders.order_id AS TEXT) LIKE ?
            OR Patients.first_name || ' ' ||
                Patients.last_name LIKE ?
            OR Technicians.first_name || ' ' ||
                Technicians.last_name LIKE ?
        GROUP BY TestOrders.order_id
        ORDER BY TestOrders.order_id
        """,
        (search_term, search_term, search_term)
    )

    st.caption(f"{len(orders_data)} order(s) found")

    if orders_data.empty:
        st.warning("No matching test orders found.")
    else:
        st.dataframe(
            orders_data,
            hide_index=True,
            width="stretch"
        )
elif page == "Results":

    st.title("Laboratory Results Management")
    st.caption("View and manage laboratory test results")
    st.divider()
    with st.expander("Record New Laboratory Result"):

        pending_results = run_query(
            """
            SELECT
                TestResults.order_id,
                TestResults.test_id,
                Patients.first_name || ' ' ||
                    Patients.last_name AS patient_name,
                LabTests.test_name,
                LabTests.unit,
                LabTests.reference_min,
                LabTests.reference_max,
                TestOrders.order_date

            FROM TestResults

            JOIN TestOrders
                ON TestResults.order_id = TestOrders.order_id

            JOIN Patients
                ON TestOrders.patient_id = Patients.patient_id

            JOIN LabTests
                ON TestResults.test_id = LabTests.test_id

            WHERE TestResults.result_value IS NULL

            ORDER BY TestResults.order_id, LabTests.test_name
            """
        )

        if pending_results.empty:
            st.info("There are no pending laboratory tests.")

        else:
            pending_labels = {
                (int(row["order_id"]), int(row["test_id"])):
                f'Order #{row["order_id"]} - '
                f'{row["patient_name"]} - {row["test_name"]}'
                for _, row in pending_results.iterrows()
            }

            selected_result = st.selectbox(
                "Select Pending Laboratory Test",
                options=list(pending_labels.keys()),
                format_func=lambda x: pending_labels[x],
                key="record_result_select"
            )

            selected_row = pending_results[
                (pending_results["order_id"] == selected_result[0])
                & (pending_results["test_id"] == selected_result[1])
            ].iloc[0]

            st.caption(
                f'Reference range: '
                f'{selected_row["reference_min"]} - '
                f'{selected_row["reference_max"]} '
                f'{selected_row["unit"]}'
            )

            with st.form(f"record_result_{selected_result}"):

                result_value = st.number_input(
                    f'Result Value ({selected_row["unit"]})',
                    min_value=0.0,
                    value=None,
                    format="%.4f"
                )

                result_date = st.date_input(
                    "Result Date"
                )

                submitted = st.form_submit_button(
                    "Record Laboratory Result"
                )

                if submitted:

                    if result_value is None:
                        st.error("A result value is required.")

                    elif result_date is None:
                        st.error("A result date is required.")

                    elif result_date.isoformat() < selected_row["order_date"]:
                        st.error(
                            "Result date cannot precede the order date."
                        )

                    else:
                        try:
                            affected = execute_query(
                                """
                                UPDATE TestResults
                                SET result_value = ?,
                                    result_date = ?
                                WHERE order_id = ?
                                    AND test_id = ?
                                    AND result_value IS NULL
                                """,
                                (
                                    float(result_value),
                                    result_date.isoformat(),
                                    selected_result[0],
                                    selected_result[1]
                                )
                            )

                            if affected == 1:
                                st.session_state["result_recorded"] = True
                                st.rerun()

                            else:
                                st.error("This test is no longer pending.")

                        except sqlite3.Error as e:
                            st.error(f"Unable to record result: {e}")

    if st.session_state.pop("result_recorded", False):
        st.success("Laboratory result recorded successfully.")

    st.divider()
    with st.expander("Update Existing Laboratory Result"):

        completed_results = run_query(
            """
            SELECT
                TestResults.order_id,
                TestResults.test_id,
                TestResults.result_value,
                TestResults.result_date,
                Patients.first_name || ' ' ||
                    Patients.last_name AS patient_name,
                LabTests.test_name,
                LabTests.unit,
                LabTests.reference_min,
                LabTests.reference_max,
                TestOrders.order_date

            FROM TestResults

            JOIN TestOrders
                ON TestResults.order_id = TestOrders.order_id

            JOIN Patients
                ON TestOrders.patient_id = Patients.patient_id

            JOIN LabTests
                ON TestResults.test_id = LabTests.test_id

            WHERE TestResults.result_value IS NOT NULL

            ORDER BY TestResults.order_id, LabTests.test_name
            """
        )

        if completed_results.empty:
            st.info("No completed results are available to update.")

        else:
            completed_labels = {
                (int(row["order_id"]), int(row["test_id"])):
                f'Order #{row["order_id"]} - '
                f'{row["patient_name"]} - {row["test_name"]}'
                for _, row in completed_results.iterrows()
            }

            selected_update = st.selectbox(
                "Select Completed Laboratory Test",
                options=list(completed_labels.keys()),
                format_func=lambda x: completed_labels[x],
                key="update_result_select"
            )

            update_row = completed_results[
                (completed_results["order_id"] == selected_update[0])
                & (completed_results["test_id"] == selected_update[1])
            ].iloc[0]

            st.caption(
                f'Reference range: '
                f'{update_row["reference_min"]} - '
                f'{update_row["reference_max"]} '
                f'{update_row["unit"]}'
            )

            with st.form(f"update_result_{selected_update}"):

                updated_value = st.number_input(
                    f'Result Value ({update_row["unit"]})',
                    min_value=0.0,
                    value=float(update_row["result_value"]),
                    format="%.4f"
                )

                updated_date = st.date_input(
                    "Result Date",
                    value=pd.to_datetime(
                        update_row["result_date"]
                    ).date()
                )

                save_result = st.form_submit_button(
                    "Save Changes"
                )

                if save_result:

                    if updated_value is None:
                        st.error("A result value is required.")

                    elif updated_date is None:
                        st.error("A result date is required.")

                    elif updated_date.isoformat() < update_row["order_date"]:
                        st.error(
                            "Result date cannot precede the order date."
                        )

                    else:
                        try:
                            affected = execute_query(
                                """
                                UPDATE TestResults
                                SET result_value = ?,
                                    result_date = ?
                                WHERE order_id = ?
                                    AND test_id = ?
                                    AND result_value IS NOT NULL
                                """,
                                (
                                    float(updated_value),
                                    updated_date.isoformat(),
                                    selected_update[0],
                                    selected_update[1]
                                )
                            )

                            if affected == 1:
                                st.session_state["result_updated"] = True
                                st.rerun()

                            else:
                                st.error("Result is no longer available.")

                        except sqlite3.Error as e:
                            st.error(f"Unable to update result: {e}")

    if st.session_state.pop("result_updated", False):
        st.success("Laboratory result updated successfully.")

    st.divider()
    with st.expander("Clear Laboratory Result"):

        clear_results = run_query(
            """
            SELECT
                TestResults.order_id,
                TestResults.test_id,
                TestResults.result_value,
                TestResults.result_date,
                Patients.first_name || ' ' ||
                    Patients.last_name AS patient_name,
                LabTests.test_name,
                LabTests.unit

            FROM TestResults

            JOIN TestOrders
                ON TestResults.order_id = TestOrders.order_id

            JOIN Patients
                ON TestOrders.patient_id = Patients.patient_id

            JOIN LabTests
                ON TestResults.test_id = LabTests.test_id

            WHERE TestResults.result_value IS NOT NULL

            ORDER BY TestResults.order_id, LabTests.test_name
            """
        )

        if clear_results.empty:
            st.info("No completed results are available to clear.")

        else:
            clear_labels = {
                (int(row["order_id"]), int(row["test_id"])):
                f'Order #{row["order_id"]} - '
                f'{row["patient_name"]} - {row["test_name"]}'
                for _, row in clear_results.iterrows()
            }

            selected_clear = st.selectbox(
                "Select Result to Clear",
                options=list(clear_labels.keys()),
                format_func=lambda x: clear_labels[x],
                key="clear_result_select"
            )

            clear_row = clear_results[
                (clear_results["order_id"] == selected_clear[0])
                & (clear_results["test_id"] == selected_clear[1])
            ].iloc[0]

            st.write(
                f'Current result: {clear_row["result_value"]} '
                f'{clear_row["unit"]}'
            )

            st.write(
                f'Result date: {clear_row["result_date"]}'
            )

            st.warning(
                "Clearing this result will remove its recorded "
                "value and date and return the test to pending. "
                "The original test request will be preserved."
            )

            with st.form(f"clear_result_{selected_clear}"):

                confirmed = st.checkbox(
                    "I confirm that I want to clear this result."
                )

                clear_button = st.form_submit_button(
                    "Clear Result"
                )

                if clear_button:

                    if not confirmed:
                        st.error("Please confirm before clearing.")

                    else:
                        try:
                            affected = execute_query(
                                """
                                UPDATE TestResults
                                SET result_value = NULL,
                                    result_date = NULL
                                WHERE order_id = ?
                                    AND test_id = ?
                                    AND result_value IS NOT NULL
                                """,
                                (
                                    selected_clear[0],
                                    selected_clear[1]
                                )
                            )

                            if affected == 1:
                                st.session_state["result_cleared"] = True
                                st.rerun()

                            else:
                                st.error("Result is no longer available.")

                        except sqlite3.Error as e:
                            st.error(f"Unable to clear result: {e}")

    if st.session_state.pop("result_cleared", False):
        st.success(
            "Laboratory result cleared successfully. "
            "The test is now pending."
        )

    st.divider()
    search = st.text_input(
        "Search laboratory results",
        placeholder="Search by patient, test name or order ID..."
    )

    status_filter = st.selectbox(
        "Filter by Result Status",
        ["All Results", "Pending", "Normal", "Low", "High"]
    )

    search_term = f"%{search.strip()}%"

    results_data = run_query(
        """
        SELECT
            TestResults.order_id AS "Order ID",
            Patients.first_name || ' ' ||
                Patients.last_name AS "Patient",
            LabTests.test_name AS "Laboratory Test",
            TestResults.result_value AS "Result",
            LabTests.unit AS "Unit",
            LabTests.reference_min AS "Reference Minimum",
            LabTests.reference_max AS "Reference Maximum",
            TestResults.result_date AS "Result Date",

            CASE
                WHEN TestResults.result_value IS NULL
                    THEN 'Pending'
                WHEN TestResults.result_value < LabTests.reference_min
                    THEN 'Low'
                WHEN TestResults.result_value > LabTests.reference_max
                    THEN 'High'
                ELSE 'Normal'
            END AS "Status"

        FROM TestResults

        JOIN TestOrders
            ON TestResults.order_id = TestOrders.order_id

        JOIN Patients
            ON TestOrders.patient_id = Patients.patient_id

        JOIN LabTests
            ON TestResults.test_id = LabTests.test_id

        WHERE
            CAST(TestResults.order_id AS TEXT) LIKE ?
            OR Patients.first_name || ' ' ||
                Patients.last_name LIKE ?
            OR LabTests.test_name LIKE ?

        ORDER BY TestResults.order_id, LabTests.test_name
        """,
        (search_term, search_term, search_term)
    )

    if status_filter != "All Results":
        results_data = results_data[
            results_data["Status"] == status_filter
        ]

    st.caption(f"{len(results_data)} result(s) found")

    if results_data.empty:
        st.warning("No matching laboratory results found.")

    else:
        st.dataframe(
            results_data,
            hide_index=True,
            width="stretch"
        )
elif page == "Search and Reports":

    st.title("Search and Reports")
    st.caption("Explore laboratory records and statistics")
    st.divider()

    report = st.selectbox(
        "Select Report",
        [
            "Patient Search",
            "Patient Test History",
            "Abnormal Results",
            "Date Range Search",
            "Laboratory Test Statistics",
            "Technician Workload",
            "Laboratory Summary"
        ]
    )

    st.divider()

    if report == "Patient Search":

        st.subheader("Patient Search")

        name = st.text_input(
            "Patient Name",
            placeholder="Enter first or last name..."
        )

        data = run_query(
            """
            SELECT
                patient_id AS "Patient ID",
                first_name AS "First Name",
                last_name AS "Last Name",
                date_of_birth AS "Date of Birth",
                phone AS "Phone"
            FROM Patients
            WHERE first_name || ' ' || last_name LIKE ?
            ORDER BY last_name, first_name
            """,
            (f"%{name.strip()}%",)
        )

    elif report == "Patient Test History":

        st.subheader("Patient Test History")

        patients = run_query(
            """
            SELECT patient_id,
                   first_name || ' ' || last_name AS name
            FROM Patients
            ORDER BY last_name, first_name
            """
        )

        patient_options = dict(
            zip(patients["patient_id"], patients["name"])
        )

        patient_id = st.selectbox(
            "Select Patient",
            list(patient_options.keys()),
            format_func=lambda x: f"{x} - {patient_options[x]}",
            index=None,
            placeholder="Choose a patient"
        )

        if patient_id is None:
            st.info("Select a patient to view their test history.")
            st.stop()

        data = run_query(
            """
            SELECT
                o.order_id AS "Order ID",
                o.order_date AS "Order Date",
                l.test_name AS "Laboratory Test",
                r.result_value AS "Result",
                l.unit AS "Unit",
                r.result_date AS "Result Date",
                CASE
                    WHEN r.result_value IS NULL THEN 'Pending'
                    WHEN r.result_value < l.reference_min THEN 'Low'
                    WHEN r.result_value > l.reference_max THEN 'High'
                    ELSE 'Normal'
                END AS "Status"
            FROM TestOrders o
            JOIN TestResults r ON o.order_id = r.order_id
            JOIN LabTests l ON r.test_id = l.test_id
            WHERE o.patient_id = ?
            ORDER BY o.order_date DESC, l.test_name
            """,
            (int(patient_id),)
        )

    elif report == "Abnormal Results":

        st.subheader("Abnormal Laboratory Results")

        abnormal_filter = st.selectbox(
            "Result Type",
            ["All Abnormal Results", "Low", "High"]
        )

        data = run_query(
            """
            SELECT
                o.order_id AS "Order ID",
                p.first_name || ' ' || p.last_name AS "Patient",
                l.test_name AS "Laboratory Test",
                r.result_value AS "Result",
                l.unit AS "Unit",
                l.reference_min AS "Reference Minimum",
                l.reference_max AS "Reference Maximum",
                r.result_date AS "Result Date",
                CASE
                    WHEN r.result_value < l.reference_min THEN 'Low'
                    ELSE 'High'
                END AS "Status"
            FROM TestResults r
            JOIN TestOrders o ON r.order_id = o.order_id
            JOIN Patients p ON o.patient_id = p.patient_id
            JOIN LabTests l ON r.test_id = l.test_id
            WHERE r.result_value < l.reference_min
               OR r.result_value > l.reference_max
            ORDER BY r.result_date DESC, o.order_id
            """
        )

        if abnormal_filter != "All Abnormal Results":
            data = data[data["Status"] == abnormal_filter]

    elif report == "Date Range Search":

        st.subheader("Test Orders by Date Range")

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=None
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=None
            )

        if start_date is None or end_date is None:
            st.info("Select a start date and an end date.")
            st.stop()

        if start_date > end_date:
            st.error("Start date cannot be after end date.")
            st.stop()

        data = run_query(
            """
            SELECT
                o.order_id AS "Order ID",
                p.first_name || ' ' || p.last_name AS "Patient",
                t.first_name || ' ' || t.last_name AS "Technician",
                o.order_date AS "Order Date",
                COUNT(r.test_id) AS "Total Tests"
            FROM TestOrders o
            JOIN Patients p ON o.patient_id = p.patient_id
            JOIN Technicians t
                ON o.technician_id = t.technician_id
            LEFT JOIN TestResults r ON o.order_id = r.order_id
            WHERE o.order_date BETWEEN ? AND ?
            GROUP BY o.order_id
            ORDER BY o.order_date, o.order_id
            """,
            (start_date.isoformat(), end_date.isoformat())
        )

    elif report == "Laboratory Test Statistics":

        st.subheader("Laboratory Test Statistics")

        data = run_query(
            """
            SELECT
                l.test_name AS "Laboratory Test",
                l.unit AS "Unit",
                COUNT(r.test_id) AS "Requested",
                COUNT(r.result_value) AS "Completed",
                COUNT(r.test_id) -
                    COUNT(r.result_value) AS "Pending",
                ROUND(AVG(r.result_value), 2) AS "Average",
                MIN(r.result_value) AS "Minimum",
                MAX(r.result_value) AS "Maximum"
            FROM LabTests l
            LEFT JOIN TestResults r ON l.test_id = r.test_id
            GROUP BY l.test_id
            ORDER BY l.test_name
            """
        )

    elif report == "Technician Workload":

        st.subheader("Technician Workload")

        data = run_query(
            """
            SELECT
                t.technician_id AS "Technician ID",
                t.first_name || ' ' || t.last_name AS "Technician",
                t.specialization AS "Specialization",
                COUNT(DISTINCT o.order_id) AS "Assigned Orders",
                COUNT(r.test_id) AS "Requested Tests",
                COUNT(r.result_value) AS "Completed Tests",
                COUNT(r.test_id) -
                    COUNT(r.result_value) AS "Pending Tests"
            FROM Technicians t
            LEFT JOIN TestOrders o
                ON t.technician_id = o.technician_id
            LEFT JOIN TestResults r ON o.order_id = r.order_id
            GROUP BY t.technician_id
            ORDER BY COUNT(DISTINCT o.order_id) DESC,
                     t.technician_id
            """
        )

        if not data.empty:
            st.bar_chart(
                data.set_index("Technician")[
                    ["Completed Tests", "Pending Tests"]
                ]
            )

    elif report == "Laboratory Summary":

        st.subheader("Laboratory Summary")

        data = run_query(
            """
            SELECT 'Registered Patients' AS "Metric",
                   COUNT(*) AS "Count"
            FROM Patients

            UNION ALL

            SELECT 'Laboratory Technicians', COUNT(*)
            FROM Technicians

            UNION ALL

            SELECT 'Available Laboratory Tests', COUNT(*)
            FROM LabTests

            UNION ALL

            SELECT 'Total Test Orders', COUNT(*)
            FROM TestOrders

            UNION ALL

            SELECT 'Requested Tests', COUNT(*)
            FROM TestResults

            UNION ALL

            SELECT 'Completed Results', COUNT(*)
            FROM TestResults
            WHERE result_value IS NOT NULL

            UNION ALL

            SELECT 'Pending Results', COUNT(*)
            FROM TestResults
            WHERE result_value IS NULL
            """
        )

    st.divider()

    st.caption(f"{len(data)} record(s) found")

    if data.empty:
        st.warning("No matching records found.")

    else:
        st.dataframe(
            data,
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            "Download Report as CSV",
            data=data.to_csv(index=False).encode("utf-8"),
            file_name=report.lower().replace(" ", "_") + ".csv",
            mime="text/csv"
        )
# Other pages
else:
    st.title(page)
    st.info("This page is currently under development.")
