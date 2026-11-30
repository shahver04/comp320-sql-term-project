
# LabTrack – Laboratory Management System

## 1. Project Overview

LabTrack is a laboratory management system developed using Python,
SQLite, and Streamlit. The application provides both a command-line
interface (CLI) and a graphical user interface (GUI).

The system simulates the management of patient records, laboratory
technicians, diagnostic tests, test orders, and laboratory results.

The purpose of this project is to demonstrate CRUD operations,
relational database design, data validation, SQL queries, and
interactive data visualization within a healthcare-related application.

## 2. Dataset

The project uses a synthetic laboratory dataset created specifically
for this application. No real patient information is used.

The initial dataset contains:

- 15 patients
- 5 laboratory technicians
- 20 laboratory tests
- 20 test orders
- 60 requested laboratory tests
- 54 completed results
- 6 pending results

The laboratory tests include hematology, clinical chemistry,
and other diagnostic measurements.

## 3. Database Design

The database consists of five related tables.

| Table | Description | Primary Key |
|---|---|---|
| Patients | Stores patient information | patient_id |
| Technicians | Stores laboratory technician information | technician_id |
| LabTests | Stores available tests, units, and reference ranges | test_id |
| TestOrders | Stores laboratory orders | order_id |
| TestResults | Stores requested tests and their results | order_id, test_id |

### Entity-Relationship Diagram

![LabTrack Entity Relationship Diagram](ERD.png)

### Strong and Weak Entities

Patients, Technicians, LabTests, and TestOrders have their own
independent primary keys and are modeled as strong entities.

TestResults is a weak associative entity whose identification
depends on TestOrders and LabTests. It uses a composite primary
key consisting of order_id and test_id, both of which are
also foreign keys.

### Relationships and Cardinality

- Patients to TestOrders (one-to-many):
  A patient can have multiple test orders, but each order
  belongs to one patient.

- Technicians to TestOrders (one-to-many):
  A technician can manage multiple test orders, but each
  order is assigned to one technician.

- TestOrders to TestResults (one-to-many):
  A test order can contain multiple requested laboratory tests,
  but each TestResults record belongs to one order.

- LabTests to TestResults (one-to-many):
  A laboratory test can appear in multiple TestResults records,
  but each record refers to one laboratory test.

- TestOrders to LabTests (many-to-many):
  An order can contain multiple laboratory tests, and a
  laboratory test can appear in multiple orders.
  This relationship is resolved through TestResults.

## 4. Application Features

### Command-Line Interface

The command-line interface provides an interactive menu
for managing laboratory records.

The main menu contains the following modules:

1. Patient management
2. Technician management
3. Laboratory test management
4. Test order management
5. Result management
6. Search and reports
7. Exit

### Graphical User Interface

The graphical interface was developed using Streamlit and
provides the following pages:

| Page | Functionality |
|---|---|
| Dashboard | Displays laboratory statistics and test completion status |
| Patients | Register, view, search, update, and delete patients |
| Technicians | Register, view, search, update, and delete technicians |
| Laboratory Tests | Create, view, search, update, and delete laboratory tests |
| Test Orders | Create, view, search, update, and delete test orders |
| Results | Record, view, filter, update, and clear laboratory results |
| Search and Reports | Generate laboratory reports and export data |

The graphical interface includes interactive forms, dropdown
menus, searchable tables, confirmation controls, summary
metrics, charts, and feedback messages.

### CRUD Operations

Both interfaces support the management of laboratory records
through Create, Read, Update, and Delete operations.

Creating a test order also creates pending TestResults records
for the selected laboratory tests.

Recording a laboratory result updates an existing pending
TestResults record with a measured value and result date.

Clearing a laboratory result sets its value and date to NULL,
returning the test to pending status without removing the
original test request.

Deleting a test order removes its associated TestResults
records through cascading deletion.

### Search and Reporting

The application provides seven search and reporting features:

- Search patients by name
- View patient laboratory history
- View abnormal laboratory results
- Search orders by date range
- Laboratory test statistics
- Technician workload report
- Laboratory summary report

The graphical interface also supports CSV report exports
and graphical visualization of laboratory statistics.

Laboratory results are classified as Low, Normal, or High
according to the reference range stored for each laboratory
test. Tests without recorded results are considered pending.

## 5. Data Integrity and Validation

The database uses the following constraints:

- PRIMARY KEY to uniquely identify records.
- FOREIGN KEY to maintain relationships between tables.
- NOT NULL to enforce required attributes.
- UNIQUE to prevent duplicate technician emails and test names.
- CHECK to prevent invalid reference ranges and negative
  laboratory result values.
- A composite primary key to prevent duplicate tests within
  the same order.
- CHECK constraints to ensure result values and result dates
  are either both present or both NULL.

ON DELETE RESTRICT prevents the deletion of referenced
patients, technicians, and laboratory tests.

ON DELETE CASCADE automatically removes associated test
results when a test order is deleted.

The application includes input validation and error handling
for invalid selections, nonexistent records, missing required
fields, invalid numeric values, invalid dates, and incorrect
date ranges.

The graphical interface also provides confirmation controls
for destructive operations and prevents laboratory results
from being recorded with dates earlier than their test orders.

## 6. How to Run the Application

### Requirements

- Python 3 (tested using Python 3.14.2)
- SQLite 3
- Streamlit 1.67.0 (GUI)
- Pandas 3.1.2 (GUI)

The external Python dependencies are listed in requirements.txt.

### Running the Command-Line Interface

Open a terminal in the project directory and execute:

```bash
python app.py
```

The main menu will appear. Enter the number corresponding
to the desired operation.

The command-line interface uses Python's standard library
and does not require Streamlit or Pandas.

### Running the Graphical User Interface

Create and activate a Python virtual environment.

On Linux, macOS, or GitHub Codespaces:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the graphical application:

```bash
python -m streamlit run gui.py
```

Open the local URL displayed in the terminal.

When using GitHub Codespaces, open the forwarded port
8501 in the browser.

To stop the application, press Ctrl+C in the terminal.

### Database Separation

The command-line interface uses labtrack.db, while the
graphical interface uses labtrack_gui.db.

Both databases use the same schema and initial synthetic
dataset. Separate database files allow the two interfaces
to be demonstrated and tested independently.

Changes made through one interface are not automatically
reflected in the other interface.

### Recreating the Database

The database can be recreated using schema.sql and seed.sql.

To create a separate fresh copy of the database, execute:

```bash
sqlite3 -bail labtrack_new.db < schema.sql
sqlite3 -bail labtrack_new.db < seed.sql
```

Use a new database filename to avoid modifying an existing
working database.

## 7. Testing

Both interfaces were manually tested to verify CRUD operations,
search functionality, reporting, and error handling.

Command-line testing included:

- SQLite database integrity check
- Foreign key integrity check
- Python syntax compilation
- Database reproducibility using schema.sql and seed.sql
- Invalid menu selections
- Nonexistent patient and order IDs
- Invalid integer inputs
- Searches with no matching records
- Invalid date ranges
- Invalid calendar dates
- Clean application exit

Graphical interface testing included:

- Patient registration, viewing, updating, and deletion
- Technician registration, viewing, updating, and deletion
- Laboratory test creation, viewing, updating, and deletion
- Test order creation, viewing, updating, and deletion
- Laboratory result recording, viewing, updating, and clearing
- Search functionality and result status filtering
- Report generation and CSV export
- Input validation and deletion confirmation
- Dashboard statistics
- Database integrity and foreign key checks
- Comparison of the CLI and GUI databases
- Python dependency verification

The database integrity checks returned "ok", and the foreign
key integrity checks returned no violations.

Recreating the database from the schema and seed files
successfully reproduced the original dataset counts.

After graphical interface testing, the GUI database was
restored from the original CLI database. A file comparison
confirmed that both database files were identical at that point.

The Python dependency check reported no broken requirements.

## 8. Project Files

| File | Purpose |
|---|---|
| app.py | Python application and command-line interface |
| gui.py | Streamlit graphical user interface |
| schema.sql | Database tables, relationships, and constraints |
| seed.sql | Initial laboratory dataset |
| labtrack.db | Command-line interface SQLite database |
| labtrack_gui.db | Graphical interface SQLite database |
| requirements.txt | External Python dependencies |
| .streamlit/config.toml | Streamlit appearance configuration |
| .gitignore | Excludes unnecessary local files from version control |
| ERD.png | Entity-relationship diagram |
| PROJECT.md | Project documentation |
| README.md | Original assignment instructions |

## 9. Conclusion

LabTrack demonstrates the implementation of a multi-table
relational database application using Python, SQLite, and
Streamlit.

The system combines CRUD operations, relational database
constraints, search functionality, aggregate reporting,
and interactive data visualization within a laboratory
management environment.

The command-line and graphical interfaces demonstrate
two different methods of interacting with a relational
database while maintaining the same underlying database design.

This application is an educational simulation and is not
intended for clinical use.
