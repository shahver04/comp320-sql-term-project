PRAGMA foreign_keys = ON;

-- Table 1: Patients
CREATE TABLE IF NOT EXISTS Patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    date_of_birth TEXT NOT NULL,
    phone TEXT
);

-- Table 2: Technicians
CREATE TABLE IF NOT EXISTS Technicians (
    technician_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    specialization TEXT NOT NULL
);

-- Table 3: Laboratory tests
CREATE TABLE IF NOT EXISTS LabTests (
    test_id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    unit TEXT NOT NULL,
    reference_min REAL NOT NULL,
    reference_max REAL NOT NULL,
    CHECK (reference_min <= reference_max)
);

-- Table 4: Laboratory orders
CREATE TABLE IF NOT EXISTS TestOrders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    technician_id INTEGER NOT NULL,
    order_date TEXT NOT NULL,

    FOREIGN KEY (patient_id)
        REFERENCES Patients(patient_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (technician_id)
        REFERENCES Technicians(technician_id)
        ON DELETE RESTRICT
);

-- Table 5: Laboratory results
CREATE TABLE IF NOT EXISTS TestResults (
    order_id INTEGER NOT NULL,
    test_id INTEGER NOT NULL,
    result_value REAL,
    result_date TEXT,

    PRIMARY KEY (order_id, test_id),

    FOREIGN KEY (order_id)
        REFERENCES TestOrders(order_id)
        ON DELETE CASCADE,

    FOREIGN KEY (test_id)
        REFERENCES LabTests(test_id)
        ON DELETE RESTRICT,

    CHECK (result_value >= 0),

    CHECK (
        (result_value IS NULL AND result_date IS NULL)
        OR
        (result_value IS NOT NULL AND result_date IS NOT NULL)
    )
);