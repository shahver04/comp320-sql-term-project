PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

-- Patients (fictional data)
INSERT INTO Patients
    (first_name, last_name, date_of_birth, phone)
VALUES
    ('Alice', 'Smith', '1985-04-12', '604-555-0101'),
    ('James', 'Wilson', '1961-09-23', '604-555-0102'),
    ('Sarah', 'Brown', '2002-06-15', '604-555-0103'),
    ('Daniel', 'Lee', '1978-03-08', '604-555-0104'),
    ('Emma', 'Martin', '1995-11-21', '604-555-0105'),
    ('Michael', 'Clark', '1958-07-14', '604-555-0106'),
    ('Olivia', 'Taylor', '2000-01-30', '604-555-0107'),
    ('Noah', 'Anderson', '1992-08-19', '604-555-0108'),
    ('Sophia', 'Thomas', '1970-05-26', '604-555-0109'),
    ('Lucas', 'White', '1988-12-03', '604-555-0110'),
    ('Isabella', 'Harris', '1999-02-17', '604-555-0111'),
    ('Ethan', 'Walker', '1965-10-09', '604-555-0112'),
    ('Mia', 'Hall', '1983-06-22', '604-555-0113'),
    ('Alexander', 'Young', '1975-09-11', '604-555-0114'),
    ('Charlotte', 'King', '2003-04-18', '604-555-0115');

-- Laboratory technicians
INSERT INTO Technicians
    (first_name, last_name, email, specialization)
VALUES
    ('Emily', 'Chen', 'emily@example.com', 'Hematology'),
    ('David', 'Miller', 'david@example.com', 'Clinical Chemistry'),
    ('Sophia', 'Lee', 'sophia@example.com', 'Immunology'),
    ('Ryan', 'Patel', 'ryan@example.com', 'Hematology'),
    ('Anna', 'Wilson', 'anna@example.com', 'Clinical Chemistry');

-- Laboratory test catalogue
-- Reference ranges are illustrative and for educational use only.
INSERT INTO LabTests
    (test_name, category, unit, reference_min, reference_max)
VALUES
    ('Hemoglobin', 'Hematology', 'g/L', 120, 160),
    ('Hematocrit', 'Hematology', '%', 36, 48),
    ('Red Blood Cell Count', 'Hematology', '10^12/L', 4.0, 5.5),
    ('White Blood Cell Count', 'Hematology', '10^9/L', 4.0, 11.0),
    ('Platelets', 'Hematology', '10^9/L', 150, 400),
    ('MCV', 'Hematology', 'fL', 80, 100),
    ('Ferritin', 'Iron Studies', 'ug/L', 30, 300),
    ('Serum Iron', 'Iron Studies', 'umol/L', 10, 30),
    ('Fasting Glucose', 'Clinical Chemistry', 'mmol/L', 3.9, 5.5),
    ('Creatinine', 'Renal Function', 'umol/L', 45, 110),
    ('Urea', 'Renal Function', 'mmol/L', 2.5, 7.8),
    ('Sodium', 'Electrolytes', 'mmol/L', 135, 145),
    ('Potassium', 'Electrolytes', 'mmol/L', 3.5, 5.0),
    ('Calcium', 'Electrolytes', 'mmol/L', 2.15, 2.55),
    ('ALT', 'Liver Function', 'U/L', 0, 40),
    ('AST', 'Liver Function', 'U/L', 0, 40),
    ('TSH', 'Endocrinology', 'mIU/L', 0.4, 4.0),
    ('Free T4', 'Endocrinology', 'pmol/L', 10, 22),
    ('Vitamin B12', 'Vitamins', 'pmol/L', 150, 650),
    ('CRP', 'Inflammation', 'mg/L', 0, 5);

-- Laboratory orders
INSERT INTO TestOrders
    (patient_id, technician_id, order_date)
VALUES
    (1, 1, '2026-11-01'),
    (2, 2, '2026-11-02'),
    (3, 3, '2026-11-03'),
    (4, 4, '2026-11-04'),
    (5, 5, '2026-11-05'),
    (6, 1, '2026-11-06'),
    (7, 2, '2026-11-07'),
    (8, 3, '2026-11-08'),
    (9, 4, '2026-11-09'),
    (10, 5, '2026-11-10'),
    (11, 1, '2026-11-11'),
    (12, 2, '2026-11-12'),
    (13, 3, '2026-11-13'),
    (14, 4, '2026-11-14'),
    (15, 5, '2026-11-15'),
    (1, 1, '2026-11-20'),
    (2, 2, '2026-11-21'),
    (3, 3, '2026-11-22'),
    (4, 4, '2026-11-27'),
    (5, 5, '2026-11-28');

-- Laboratory results
INSERT INTO TestResults
    (order_id, test_id, result_value, result_date)
VALUES
    (1, 1, 105, '2026-11-01'),
    (1, 5, 245, '2026-11-01'),
    (1, 7, 12, '2026-11-01'),

    (2, 9, 6.2, '2026-11-02'),
    (2, 10, 85, '2026-11-02'),
    (2, 12, 140, '2026-11-02'),

    (3, 17, 2.1, '2026-11-03'),
    (3, 18, 15, '2026-11-03'),
    (3, 19, 310, '2026-11-03'),

    (4, 1, 145, '2026-11-04'),
    (4, 4, 12.5, '2026-11-04'),
    (4, 5, 280, '2026-11-04'),

    (5, 12, 138, '2026-11-05'),
    (5, 13, 4.2, '2026-11-05'),
    (5, 14, 2.35, '2026-11-05'),

    (6, 1, 132, '2026-11-06'),
    (6, 2, 40, '2026-11-06'),
    (6, 3, 4.6, '2026-11-06'),

    (7, 10, 115, '2026-11-07'),
    (7, 11, 8.5, '2026-11-07'),
    (7, 13, 4.8, '2026-11-07'),

    (8, 17, 5.8, '2026-11-08'),
    (8, 18, 9.5, '2026-11-08'),
    (8, 20, 3.2, '2026-11-08'),

    (9, 1, 138, '2026-11-09'),
    (9, 5, 135, '2026-11-09'),
    (9, 6, 92, '2026-11-09'),

    (10, 15, 55, '2026-11-10'),
    (10, 16, 48, '2026-11-10'),
    (10, 9, 5.1, '2026-11-10'),

    (11, 1, 118, '2026-11-11'),
    (11, 7, 18, '2026-11-11'),
    (11, 8, 8.5, '2026-11-11'),

    (12, 10, 95, '2026-11-12'),
    (12, 12, 142, '2026-11-12'),
    (12, 13, 4.5, '2026-11-12'),

    (13, 17, 1.8, '2026-11-13'),
    (13, 19, 420, '2026-11-13'),
    (13, 20, 8.2, '2026-11-13'),

    (14, 1, 150, '2026-11-14'),
    (14, 4, 7.5, '2026-11-14'),
    (14, 5, 310, '2026-11-14'),

    (15, 9, 4.7, '2026-11-15'),
    (15, 14, 2.4, '2026-11-15'),
    (15, 19, 280, '2026-11-15'),

    (16, 1, 115, '2026-11-20'),
    (16, 5, 250, '2026-11-20'),
    (16, 7, 24, '2026-11-20'),

    (17, 9, 5.8, '2026-11-21'),
    (17, 10, 82, '2026-11-21'),
    (17, 12, 139, '2026-11-21'),

    (18, 17, 2.3, '2026-11-22'),
    (18, 18, 16, '2026-11-22'),
    (18, 19, NULL, NULL),

    (19, 1, 142, '2026-11-27'),
    (19, 4, NULL, NULL),
    (19, 5, NULL, NULL),

    (20, 12, NULL, NULL),
    (20, 13, NULL, NULL),
    (20, 14, NULL, NULL);

COMMIT;