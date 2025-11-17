# Pharmacy Management System - Usage Guide

## Overview
This is a comprehensive full-stack Pharmacy Management System designed for managing pharmacy operations including medicine inventory, patient records, invoices, and supplier management.

## User Roles

### 1. Patient
**Can:**
- Register and login to their account
- Browse available medicines
- Create invoices for medicine purchases
- View their invoice history
- Track total spending

**Cannot:**
- Add or modify medicines
- View other patients' data
- Access supplier information

### 2. Doctor
**Can:**
- Register and login with specialization
- View all medicines in inventory
- Access all patient records
- View patient spending using the stored function
- Review invoice history
- Access payment information

**Cannot:**
- Add or modify medicines
- Create invoices for patients

### 3. Supplier
**Can:**
- Register and login with company information
- Add new medicines to the system
- Update medicine information
- Record medicine supplies
- Automatically update inventory stock
- View all suppliers

**Cannot:**
- Create invoices
- Access patient medical records directly

## Features Demonstration

### Authentication System

#### Registration
1. Navigate to http://localhost:5000
2. Click "Register here"
3. Fill in username and password
4. Select role (Patient/Doctor/Supplier)
5. Fill role-specific fields:
   - **Patient**: Name, email, birth date, address
   - **Doctor**: Name, specialization, email
   - **Supplier**: Company name, email, location
6. Click "Register"

#### Login
1. Enter your username and password
2. Click "Login"
3. Redirected to role-specific dashboard

### Dashboard Features

#### Statistics Overview
All users see:
- Total Medicines in inventory
- Total Patients registered
- Total Invoices created
- Total Revenue generated

#### Medicine Management (Supplier Only)
1. Navigate to "Medicines" section
2. Click "Add Medicine" button
3. Fill in medicine details:
   - Medicine Name
   - Brand Name
   - Dosage
   - Category
   - Manufacture Date
   - Expiry Date
   - Batch Number
   - Initial Quantity
   - Price
   - Description
4. Click "Add Medicine"
5. Medicine is added to inventory

**Medicine Features:**
- View all medicines with details
- Low stock indicator (< 10 units)
- Expired medicine indicator
- Search and filter capabilities

#### Invoice Processing (Patient)
1. Navigate to "Invoices" section
2. Click "Create Invoice"
3. Select medicine from dropdown
4. Enter quantity
5. Optionally enter discount amount
6. Click "Create Invoice"

**Behind the scenes (Stored Procedure):**
```sql
CALL process_invoice(patient_id, medicine_id, quantity, discount)
```
This procedure:
- Validates medicine stock availability
- Calculates subtotal with discount
- Creates invoice record
- Updates medicine inventory automatically
- Returns invoice details

#### Patient Spending (Doctor/Supplier View)
1. Navigate to "Patients" section
2. View list of all patients
3. Click "Spending" button for any patient

**Behind the scenes (Stored Function):**
```sql
SELECT calculate_patient_spending(patient_id)
```
Returns total amount spent by the patient across all invoices.

### Trigger Demonstrations

#### Trigger 1: Automatic Invoice Total Update
**Event:** When invoice items are added
**Action:** Automatically recalculates invoice total and quantity

```sql
-- Trigger: update_invoice_total_after_insert
-- Fires after INSERT on Invoice_Medicine
```

**Example:**
1. Create invoice with Medicine A (quantity: 2, price: $10)
2. Invoice total automatically set to $20
3. Add another item to same invoice
4. Invoice total automatically updated

#### Trigger 2: Expired Medicine Prevention
**Event:** Before adding medicine to invoice
**Action:** Checks expiry date and prevents sale if expired

```sql
-- Trigger: check_medicine_expiry_before_invoice
-- Fires before INSERT on Invoice_Medicine
```

**Example:**
1. Try to create invoice with expired medicine
2. System blocks the transaction
3. Error message: "Cannot sell expired medicine"

## API Testing

You can test the API endpoints using curl or Postman:

### Register a Patient
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_patient",
    "password": "password123",
    "role": "patient",
    "fname": "John",
    "lname": "Doe",
    "email": "john@example.com",
    "bdate": "1990-01-15",
    "country": "USA",
    "state": "California",
    "city": "Los Angeles"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_patient",
    "password": "password123"
  }'
```

### Get All Medicines
```bash
curl http://localhost:5000/api/medicines
```

### Add Medicine (Supplier)
```bash
curl -X POST http://localhost:5000/api/medicines \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Paracetamol",
    "brand": "Panadol",
    "dosage": "500mg",
    "description": "Pain reliever and fever reducer",
    "manufacture_date": "2024-01-01",
    "expiry_date": "2026-01-01",
    "batch_no": "PCM2024001",
    "category": "Analgesic",
    "quantity": 100,
    "price": 5.99
  }'
```

### Create Invoice (Patient)
```bash
curl -X POST http://localhost:5000/api/invoices \
  -H "Content-Type: application/json" \
  -d '{
    "medicine_id": 1,
    "quantity": 2,
    "discount": 0.50
  }'
```

### Get Patient Spending
```bash
curl http://localhost:5000/api/patients/1/spending
```

## Database Features

### Stored Function: calculate_patient_spending()
**Purpose:** Calculate total spending for a patient
**Usage:** Automatically called when viewing patient spending
**SQL:**
```sql
SELECT calculate_patient_spending(1); -- Returns total for patient 1
```

### Stored Procedure: process_invoice()
**Purpose:** Create invoice with automatic stock management
**Parameters:**
- patient_id: ID of the patient
- medicine_id: ID of the medicine
- quantity: Number of units
- discount: Discount amount in dollars

**Features:**
- Validates stock availability
- Calculates subtotal with discount
- Creates invoice and invoice items
- Updates medicine inventory
- Returns invoice details

### Triggers

#### 1. update_invoice_total_after_insert
**Table:** Invoice_Medicine
**Event:** AFTER INSERT
**Purpose:** Automatically update invoice totals

#### 2. check_medicine_expiry_before_invoice
**Table:** Invoice_Medicine
**Event:** BEFORE INSERT
**Purpose:** Prevent selling expired medicines

## Common Workflows

### Workflow 1: Complete Medicine Purchase
1. **Supplier** adds medicine to inventory
2. **Supplier** records the supply
3. **Patient** logs in and browses medicines
4. **Patient** creates invoice (calls stored procedure)
5. System validates stock and expiry (trigger)
6. Invoice created, stock updated automatically
7. **Patient** can view invoice history
8. **Doctor** can check patient's total spending (stored function)

### Workflow 2: Inventory Management
1. **Supplier** checks low stock medicines
2. **Supplier** adds new stock quantity
3. System updates Medicine_Supplier records
4. Inventory automatically updated
5. Medicine available for patient purchases

### Workflow 3: Patient Monitoring
1. **Doctor** views patient list
2. **Doctor** clicks on patient spending
3. System calls stored function
4. Returns total spending across all invoices
5. **Doctor** can review patient's invoice history

## Error Handling

### Common Errors and Solutions

**Error:** "Insufficient stock for this medicine"
- **Cause:** Trying to purchase more than available
- **Solution:** Reduce quantity or wait for stock update

**Error:** "Cannot sell expired medicine"
- **Cause:** Medicine expiry date has passed
- **Solution:** Remove expired medicine or update inventory

**Error:** "Invalid credentials"
- **Cause:** Wrong username or password
- **Solution:** Check credentials or register new account

**Error:** "Unauthorized"
- **Cause:** Trying to access feature without permission
- **Solution:** Login with appropriate role

## Security Features

1. **Password Hashing:** All passwords stored as SHA-256 hashes
2. **Session Management:** Secure session-based authentication
3. **Role-Based Access:** Each role has specific permissions
4. **SQL Injection Prevention:** Parameterized queries throughout
5. **Input Validation:** Both client and server-side validation

## Performance Optimization

1. **Database Indexing:** Primary and foreign keys indexed
2. **Prepared Statements:** Reusable query plans
3. **Connection Pooling:** Efficient database connections
4. **Minimal Queries:** Stored procedures reduce round trips

## Best Practices

1. **Regular Backups:** Backup database regularly
2. **Update Inventory:** Keep medicine stock updated
3. **Monitor Expiry:** Regularly check for expired medicines
4. **Review Invoices:** Periodically audit invoice records
5. **User Management:** Remove inactive users

## Future Enhancements

Potential improvements:
- Email notifications for low stock
- SMS alerts for invoice creation
- Advanced reporting and analytics
- Prescription management
- Multi-pharmacy support
- Mobile application
- Barcode scanning
- Automated reordering

## Support

For issues or questions:
1. Check the README.md for setup instructions
2. Review this usage guide
3. Check API endpoint responses for error details
4. Review server logs for debugging
5. Open GitHub issue for bugs or feature requests

---

**Version:** 1.0.0
**Last Updated:** November 2024
