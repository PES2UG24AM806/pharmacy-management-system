CREATE DATABASE IF NOT EXISTS pharm_db;
USE pharm_db;


-- Pharmacy Management System Database Schema
-- Enhanced with User Authentication, Trigger, Function, and Procedure

-- ---------------------------------
-- User Authentication Table
-- ---------------------------------

CREATE TABLE Users (
    User_id INT AUTO_INCREMENT PRIMARY KEY,
    Username VARCHAR(50) UNIQUE NOT NULL,
    Password_hash VARCHAR(255) NOT NULL,
    Role ENUM('doctor', 'patient', 'supplier') NOT NULL,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

SELECT * FROM Users;

-- ---------------------------------
-- Tables with no foreign keys
-- ---------------------------------

CREATE TABLE Patient (
    Patient_id INT AUTO_INCREMENT PRIMARY KEY,
    User_id INT UNIQUE,
    Fname VARCHAR(50),
    Minit CHAR(1),
    Lname VARCHAR(50),
    Country VARCHAR(50),
    State VARCHAR(50),
    City VARCHAR(50),
    Street VARCHAR(100),
    Bdate DATE,
    Email VARCHAR(100) UNIQUE,
    FOREIGN KEY (User_id) REFERENCES Users(User_id) ON DELETE CASCADE
);

SELECT * FROM Patient;

CREATE TABLE Supplier (
    Supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    User_id INT UNIQUE,
    Supplier_Name VARCHAR(100),
    Email VARCHAR(100) UNIQUE,
    Current_location VARCHAR(100),
    Company_Name VARCHAR(100),
    FOREIGN KEY (User_id) REFERENCES Users(User_id) ON DELETE CASCADE
);

SELECT * FROM Supplier;

CREATE TABLE Medicine (
    Medicine_id INT AUTO_INCREMENT PRIMARY KEY,
    Medicine_name VARCHAR(100),
    Brand_Name VARCHAR(100),
    Dosage VARCHAR(50),
    Description TEXT,
    Manufacture_date DATE,
    Expiry_date DATE,
    Batch_no VARCHAR(50),
    Category_type VARCHAR(50),
    Quantity_in_Stock INT DEFAULT 0,
    Price DECIMAL(10, 2)
);

SELECT * FROM Medicine;

-- ---------------------------------
-- Tables with foreign keys
-- ---------------------------------

CREATE TABLE Patient_Phone (
    Patient_id INT,
    Phone VARCHAR(20),
    PRIMARY KEY (Patient_id, Phone),
    FOREIGN KEY (Patient_id) REFERENCES Patient(Patient_id) ON DELETE CASCADE
);

SELECT * FROM Patient_Phone;

CREATE TABLE Doctor (
    Doctor_id INT AUTO_INCREMENT PRIMARY KEY,
    User_id INT UNIQUE,
    Doctor_Name VARCHAR(100),
    Specialization VARCHAR(100),
    Email VARCHAR(100) UNIQUE,
    Patient_id INT,
    FOREIGN KEY (User_id) REFERENCES Users(User_id) ON DELETE CASCADE,
    FOREIGN KEY (Patient_id) REFERENCES Patient(Patient_id) ON DELETE SET NULL
);

SELECT * FROM Doctor;

CREATE TABLE Prescription (
    Prescription_id INT AUTO_INCREMENT PRIMARY KEY,
    Doctor_id INT NOT NULL,
    Patient_id INT NOT NULL,
    Medicine_id INT NOT NULL,
    Prescribed_date DATE DEFAULT (CURRENT_DATE),
    Dosage_instructions VARCHAR(255),
    Quantity INT NOT NULL,
    Status ENUM('pending', 'fulfilled', 'cancelled') DEFAULT 'pending',
    Notes TEXT,
    FOREIGN KEY (Doctor_id) REFERENCES Doctor(Doctor_id) ON DELETE CASCADE,
    FOREIGN KEY (Patient_id) REFERENCES Patient(Patient_id) ON DELETE CASCADE,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id) ON DELETE CASCADE
);

SELECT * FROM Prescription;

CREATE TABLE Medicine_Supplier (
    Medicine_id INT,
    Supplier_id INT,
    Supply_date DATE DEFAULT (CURRENT_DATE),
    Quantity_supplied INT,
    PRIMARY KEY (Medicine_id, Supplier_id),
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id) ON DELETE CASCADE,
    FOREIGN KEY (Supplier_id) REFERENCES Supplier(Supplier_id) ON DELETE CASCADE
);

SELECT * FROM Medicine_Supplier;

CREATE TABLE Invoice (
    Invoice_id INT AUTO_INCREMENT PRIMARY KEY,
    Invoice_date DATE DEFAULT (CURRENT_DATE),
    Patient_id INT,
    Prescription_id INT,
    Total_Amount DECIMAL(10, 2) DEFAULT 0.00,
    Quantity INT DEFAULT 0,
    FOREIGN KEY (Patient_id) REFERENCES Patient(Patient_id) ON DELETE CASCADE,
    FOREIGN KEY (Prescription_id) REFERENCES Prescription(Prescription_id) ON DELETE SET NULL
);

SELECT * FROM Invoice;

-- ---------------------------------
-- Tables with multiple foreign keys
-- ---------------------------------

CREATE TABLE Invoice_Medicine (
    Invoice_id INT,
    Medicine_id INT,
    Quantity INT DEFAULT 1,
    Subtotal DECIMAL(10, 2),
    Unit_price DECIMAL(10, 2),
    Discount DECIMAL(10, 2) DEFAULT 0.00,
    PRIMARY KEY (Invoice_id, Medicine_id),
    FOREIGN KEY (Invoice_id) REFERENCES Invoice(Invoice_id) ON DELETE CASCADE,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id) ON DELETE CASCADE
);

CREATE TABLE Payment (
    Payment_id INT AUTO_INCREMENT PRIMARY KEY,
    Payment_mode VARCHAR(50),
    Payment_date DATE DEFAULT (CURRENT_DATE),
    Amount DECIMAL(10, 2),
    Status VARCHAR(20) DEFAULT 'pending',
    Supplier_id INT,
    Invoice_id INT,
    FOREIGN KEY (Supplier_id) REFERENCES Supplier(Supplier_id) ON DELETE SET NULL,
    FOREIGN KEY (Invoice_id) REFERENCES Invoice(Invoice_id) ON DELETE SET NULL
    -- Note: CHECK constraint removed due to MySQL limitation with ON DELETE SET NULL
    -- Application logic should ensure at least one of Supplier_id or Invoice_id is set
);

SELECT * FROM Payment;

-- ---------------------------------
-- STORED FUNCTION: Calculate Patient Total Spending
-- ---------------------------------

DELIMITER //

CREATE FUNCTION calculate_patient_spending(p_patient_id INT)
RETURNS DECIMAL(10, 2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE total_spending DECIMAL(10, 2);
    
    SELECT COALESCE(SUM(Total_Amount), 0.00)
    INTO total_spending
    FROM Invoice
    WHERE Patient_id = p_patient_id;
    
    RETURN total_spending;
END //

DELIMITER ;

-- ---------------------------------
-- STORED PROCEDURE: Process New Invoice with Prescription
-- ---------------------------------

DELIMITER //

CREATE PROCEDURE process_invoice(
    IN p_patient_id INT,
    IN p_prescription_id INT,
    IN p_medicine_id INT,
    IN p_quantity INT,
    IN p_discount DECIMAL(10, 2)
)
BEGIN
    DECLARE v_unit_price DECIMAL(10, 2);
    DECLARE v_subtotal DECIMAL(10, 2);
    DECLARE v_invoice_id INT;
    DECLARE v_available_stock INT;
    DECLARE v_prescription_qty INT;
    DECLARE v_prescription_status VARCHAR(20);
    
    -- Check if prescription exists and is pending
    IF p_prescription_id IS NOT NULL THEN
        SELECT Quantity, Status
        INTO v_prescription_qty, v_prescription_status
        FROM Prescription
        WHERE Prescription_id = p_prescription_id 
          AND Patient_id = p_patient_id
          AND Medicine_id = p_medicine_id;
        
        IF v_prescription_status != 'pending' THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Prescription has already been fulfilled or cancelled';
        END IF;
        
        IF p_quantity != v_prescription_qty THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Quantity must match prescription';
        END IF;
    ELSE
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Valid prescription required to purchase medicine';
    END IF;
    
    -- Check if medicine exists and has sufficient stock
    SELECT Price, Quantity_in_Stock
    INTO v_unit_price, v_available_stock
    FROM Medicine
    WHERE Medicine_id = p_medicine_id;
    
    IF v_available_stock < p_quantity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Insufficient stock for this medicine';
    END IF;
    
    -- Calculate subtotal
    SET v_subtotal = (v_unit_price * p_quantity) - p_discount;
    
    -- Create new invoice
    INSERT INTO Invoice (Patient_id, Prescription_id, Total_Amount, Quantity, Invoice_date)
    VALUES (p_patient_id, p_prescription_id, v_subtotal, p_quantity, CURRENT_DATE);
    
    SET v_invoice_id = LAST_INSERT_ID();
    
    -- Add medicine to invoice
    INSERT INTO Invoice_Medicine (Invoice_id, Medicine_id, Quantity, Subtotal, Unit_price, Discount)
    VALUES (v_invoice_id, p_medicine_id, p_quantity, v_subtotal, v_unit_price, p_discount);
    
    -- Update medicine stock
    UPDATE Medicine
    SET Quantity_in_Stock = Quantity_in_Stock - p_quantity
    WHERE Medicine_id = p_medicine_id;
    
    -- Mark prescription as fulfilled
    UPDATE Prescription
    SET Status = 'fulfilled'
    WHERE Prescription_id = p_prescription_id;
    
    SELECT v_invoice_id AS invoice_id, v_subtotal AS total_amount;
END //

DELIMITER ;

-- ---------------------------------
-- TRIGGER: Update Invoice Total on Invoice_Medicine Insert
-- ---------------------------------

DELIMITER //

CREATE TRIGGER update_invoice_total_after_insert
AFTER INSERT ON Invoice_Medicine
FOR EACH ROW
BEGIN
    UPDATE Invoice
    SET Total_Amount = (
        SELECT COALESCE(SUM(Subtotal), 0.00)
        FROM Invoice_Medicine
        WHERE Invoice_id = NEW.Invoice_id
    ),
    Quantity = (
        SELECT COALESCE(SUM(Quantity), 0)
        FROM Invoice_Medicine
        WHERE Invoice_id = NEW.Invoice_id
    )
    WHERE Invoice_id = NEW.Invoice_id;
END //

DELIMITER ;

-- ---------------------------------
-- Additional TRIGGER: Prevent expired medicine sales
-- ---------------------------------

DELIMITER //

CREATE TRIGGER check_medicine_expiry_before_invoice
BEFORE INSERT ON Invoice_Medicine
FOR EACH ROW
BEGIN
    DECLARE v_expiry_date DATE;
    
    SELECT Expiry_date INTO v_expiry_date
    FROM Medicine
    WHERE Medicine_id = NEW.Medicine_id;
    
    IF v_expiry_date < CURRENT_DATE THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot sell expired medicine';
    END IF;
END //

DELIMITER ;

SHOW FUNCTION STATUS WHERE Db = 'pharm_db';    

SHOW PROCEDURE STATUS WHERE Db = 'pharm_db';

SHOW TRIGGERS;


