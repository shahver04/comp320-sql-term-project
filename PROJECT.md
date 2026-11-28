# LabTrack – Laboratory Management System

## 1. Project Overview

LabTrack is a command-line laboratory management system developed
using Python and SQLite. The application simulates the management
of patient records, laboratory technicians, diagnostic tests,
test orders, and laboratory results.

The purpose of this project is to demonstrate CRUD operations,
relational database design, data validation, and SQL queries
within a healthcare-related application.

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

Patients, Technicians, LabTests, and TestOrders are strong
entities because each has its own primary key.

TestResults is a weak associative entity because its existence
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
  A test order can contain multiple laboratory test results.

- LabTests to TestResults (one-to-many):
  A laboratory test can appear in multiple test orders.

- TestOrders to LabTests (many-to-many):
  An order can contain multiple laboratory tests, and a
  laboratory test can appear in multiple orders.
  This relationship is resolved through TestResults.

## 4. Application Features

### CRUD Operations

The application supports creating, reading, updating, and
deleting records through an interactive command-line interface.

The main menu provides the following modules:

1. Patient management
2. Technician management
3. Laboratory test management
4. Test order management
5. Result management
6. Search and reports
7. Exit

### Search and Reporting

The application provides seven search and reporting features:

- Search patients by name
- View patient laboratory history
- View abnormal laboratory results
- Search orders by date range
- Laboratory test statistics
- Technician workload report
- Laboratory summary report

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

The application also handles invalid menu selections,
nonexistent records, invalid integer inputs, invalid dates,
and incorrect date ranges.

## 6. How to Run the Application

### Requirements

- Python 3
- SQLite 3

### Running LabTrack

Open a terminal in the project directory and execute:

```bash
python app.py
```

The main menu will appear. Enter the number corresponding
to the desired operation.

### Recreating the Database

The database can be recreated using schema.sql and seed.sql.

To create a separate fresh copy of the database, execute:

```bash
sqlite3 -bail labtrack_new.db < schema.sql
sqlite3 -bail labtrack_new.db < seed.sql
```

The application uses labtrack.db as its working database.

## 7. Testing

The application was manually tested to verify CRUD operations,
search functionality, reporting, and error handling.

Additional tests included:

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

The database integrity check returned "ok", and the foreign
key integrity check returned no violations.

Recreating the database from the schema and seed files
successfully reproduced the original dataset counts.

## 8. Project Files

| File | Purpose |
|---|---|
| app.py | Python application and command-line interface |
| schema.sql | Database tables, relationships, and constraints |
| seed.sql | Initial laboratory dataset |
| labtrack.db | SQLite database |
| ERD.png | Entity-relationship diagram |
| PROJECT.md | Project documentation |
| README.md | Original assignment instructions |

## 9. Conclusion

LabTrack demonstrates the implementation of a multi-table
relational database application using Python and SQLite.
The system combines CRUD operations, relational database
constraints, search functionality, and aggregate reporting
within a laboratory management environment.

This application is an educational simulation and is not
intended for clinical use.