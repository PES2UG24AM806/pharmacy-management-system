# 🏥 Pharmacy Management System

A comprehensive full-stack Pharmacy Management System built with Python Flask backend and HTML/CSS/JavaScript frontend.

## Features

### User Management
- **Multi-role Authentication**: Support for Doctor, Patient, and Supplier roles
- Secure user registration and login system
- Role-based access control and dashboards

### Core Functionalities
- **Medicine Management**: Add, view, and manage medicine inventory
- **Invoice Processing**: Create invoices using stored procedures
- **Patient Records**: Track patient information and spending
- **Supplier Management**: Manage suppliers and medicine supplies
- **Payment Tracking**: Record and monitor payments

### Database Features
- **Stored Function**: `calculate_patient_spending()` - Calculate total spending for a patient
- **Stored Procedure**: `process_invoice()` - Automated invoice creation with stock management
- **Triggers**: 
  - Automatic invoice total updates on invoice items
  - Prevent sales of expired medicines

## Technology Stack

### Backend
- Python 3.x
- Flask (Web Framework)
- PyMySQL (Database Connector)
- Flask-CORS (Cross-Origin Resource Sharing)

### Frontend
- HTML5
- CSS3 (Modern responsive design)
- Vanilla JavaScript (ES6+)

### Database
- MySQL 8.0+

## Project Structure

```
pharmacy-management-system/
├── backend/
│   ├── schema.sql          # Database schema with triggers, functions, procedures
│   ├── database.py         # Database connection and utilities
│   └── auth.py             # Authentication logic
├── frontend/
│   ├── templates/
│   │   ├── index.html      # Login/Registration page
│   │   └── dashboard.html  # Main dashboard
│   └── static/
│       ├── css/
│       │   └── style.css   # Application styles
│       └── js/
│           ├── auth.js     # Authentication logic
│           └── dashboard.js # Dashboard functionality
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # Project documentation
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/pushkar-gr/temp-Pharmacy-Management-System.git
cd temp-Pharmacy-Management-System
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Setup Database
1. Start your MySQL server
2. Login to MySQL:
```bash
mysql -u root -p
```

3. Create the database:
```sql
CREATE DATABASE pharmacy_db;
USE pharmacy_db;
SOURCE backend/schema.sql;
```

### Step 4: Configure Environment
1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and update with your database credentials:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=pharmacy_db
SECRET_KEY=your-secret-key-here
```

### Step 5: Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage Guide

### 1. User Registration
- Navigate to `http://localhost:5000`
- Click "Register here"
- Select your role (Patient, Doctor, or Supplier)
- Fill in the required information based on your role
- Click "Register"

### 2. Login
- Enter your username and password
- Click "Login"
- You will be redirected to your role-specific dashboard

### 3. Role-Specific Features

#### Patient Dashboard
- View available medicines
- Create invoices for medicine purchases
- View your invoice history
- Track your total spending

#### Doctor Dashboard
- View all medicines
- View patient list and their spending
- Access invoice records
- View payment information

#### Supplier Dashboard
- Add new medicines to inventory
- Update medicine information
- Supply medicines to increase stock
- View supplier information and medicine supplies

## Database Schema

### Key Tables
- **Users**: Authentication and user roles
- **Patient**: Patient personal information
- **Doctor**: Doctor information and specialization
- **Supplier**: Supplier and company details
- **Medicine**: Medicine inventory with stock tracking
- **Invoice**: Sales invoices
- **Invoice_Medicine**: Invoice line items
- **Payment**: Payment records

### Database Functions & Procedures

#### Function: `calculate_patient_spending`
```sql
SELECT calculate_patient_spending(patient_id);
```
Returns the total spending amount for a specific patient.

#### Procedure: `process_invoice`
```sql
CALL process_invoice(patient_id, medicine_id, quantity, discount);
```
Creates a new invoice, validates stock, updates inventory, and returns invoice details.

#### Triggers
- `update_invoice_total_after_insert`: Automatically updates invoice totals
- `check_medicine_expiry_before_invoice`: Prevents sale of expired medicines

## API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - User login
- `POST /api/logout` - User logout
- `GET /api/profile` - Get user profile

### Medicines
- `GET /api/medicines` - List all medicines
- `GET /api/medicines/<id>` - Get medicine details
- `POST /api/medicines` - Add new medicine (Supplier only)
- `PUT /api/medicines/<id>` - Update medicine (Supplier only)

### Invoices
- `GET /api/invoices` - List invoices
- `GET /api/invoices/<id>` - Get invoice details
- `POST /api/invoices` - Create invoice (uses stored procedure)

### Patients
- `GET /api/patients` - List patients
- `GET /api/patients/<id>/spending` - Get patient spending (uses function)

### Suppliers
- `GET /api/suppliers` - List suppliers
- `POST /api/medicine-suppliers` - Record medicine supply

### Payments
- `GET /api/payments` - List payments
- `POST /api/payments` - Create payment

### Statistics
- `GET /api/stats` - Dashboard statistics

## Security Features
- Password hashing using SHA-256
- Session-based authentication
- Role-based access control
- SQL injection prevention using parameterized queries
- CORS configuration for API security

## Development

### Running in Development Mode
```bash
FLASK_ENV=development python app.py
```

### Database Migrations
To update the database schema:
1. Modify `backend/schema.sql`
2. Backup existing data
3. Drop and recreate database
4. Reload schema

## Troubleshooting

### Common Issues

**Issue**: Registration fails but Users table is empty
- **Solution**: The Flask app and MySQL client may be using different databases. 
  - Check the database name printed when Flask starts (look for "Database: ...")
  - Make sure your `.env` file has `DB_NAME=your_database_name` matching the database you created
  - Example: If you ran `mysql -u root tempdbms -p < schema.sql`, set `DB_NAME=tempdbms` in `.env`
  - Verify with: `mysql -u root -p -e "USE your_database_name; SELECT * FROM Users;"`

**Issue**: Cannot connect to database
- **Solution**: Check MySQL is running and credentials in `.env` are correct

**Issue**: Module not found errors
- **Solution**: Ensure all dependencies are installed: `pip install -r requirements.txt`

**Issue**: Port 5000 already in use
- **Solution**: Stop other applications using port 5000 or change port in `app.py`

**Issue**: 404 errors on API calls
- **Solution**: Ensure Flask server is running and check browser console for errors

## Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## License
This project is open source and available under the MIT License.

## Contact
For questions or support, please open an issue on GitHub.

---

**Note**: This is a DBMS project demonstrating full-stack development with database integration including triggers, functions, and stored procedures.