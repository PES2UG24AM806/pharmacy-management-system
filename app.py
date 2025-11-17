from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.database import execute_query, call_procedure, get_db_connection
from backend.auth import register_user, login_user, get_user_profile, create_profile

app = Flask(__name__, 
            static_folder='frontend/static',
            template_folder='frontend/templates')
app.secret_key = os.getenv('SECRET_KEY', 'pharmacy-secret-key-change-in-production')
CORS(app)

# Serve frontend
@app.route('/')
def index():
    return send_from_directory('frontend/templates', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if path.endswith('.html'):
        return send_from_directory('frontend/templates', path)
    return send_from_directory('frontend', path)

# ==================== Authentication Routes ====================

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    role = data.get('role')
    
    if not all([username, password, role]):
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400
    
    result = register_user(username, password, role)
    
    if result['success']:
        # Create profile
        try:
            profile_created = create_profile(result['user_id'], role, data)
            if profile_created:
                return jsonify(result), 201
            print(f"Profile creation failed for user_id: {result['user_id']}, role: {role}")
            return jsonify({'success': False, 'error': 'Failed to create profile'}), 500
        except Exception as e:
            print(f"Profile creation exception: {e}")
            return jsonify({'success': False, 'error': 'Failed to create profile'}), 500
    
    return jsonify(result), 400

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not all([username, password]):
        return jsonify({'success': False, 'error': 'Missing credentials'}), 400
    
    result = login_user(username, password)
    
    if result['success']:
        session['user_id'] = result['user']['User_id']
        session['role'] = result['user']['Role']
        return jsonify(result), 200
    
    return jsonify(result), 401

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True}), 200

@app.route('/api/profile', methods=['GET'])
def api_profile():
    user_id = session.get('user_id')
    role = session.get('role')
    
    if not user_id:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    
    profile = get_user_profile(user_id, role)
    if profile:
        return jsonify({'success': True, 'profile': profile}), 200
    
    return jsonify({'success': False, 'error': 'Profile not found'}), 404

# ==================== Medicine Routes ====================

@app.route('/api/medicines', methods=['GET'])
def get_medicines():
    try:
        query = "SELECT * FROM Medicine WHERE Quantity_in_Stock > 0 ORDER BY Medicine_name"
        medicines = execute_query(query)
        return jsonify({'success': True, 'medicines': medicines}), 200
    except Exception as e:
        # Log error internally but don't expose details to user
        print(f"Error loading medicines: {e}")
        return jsonify({'success': False, 'error': 'Failed to load medicines'}), 500

@app.route('/api/medicines/<int:medicine_id>', methods=['GET'])
def get_medicine(medicine_id):
    try:
        query = "SELECT * FROM Medicine WHERE Medicine_id = %s"
        medicine = execute_query(query, (medicine_id,), fetch_one=True, fetch_all=False)
        if medicine:
            return jsonify({'success': True, 'medicine': medicine}), 200
        return jsonify({'success': False, 'error': 'Medicine not found'}), 404
    except Exception as e:
        print(f"Error loading medicine: {e}")
        return jsonify({'success': False, 'error': 'Failed to load medicine'}), 500

@app.route('/api/medicines', methods=['POST'])
def add_medicine():
    # Only suppliers can add medicine
    if session.get('role') != 'supplier':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    data = request.json
    try:
        query = """
            INSERT INTO Medicine (Medicine_name, Brand_Name, Dosage, Description, 
                                 Manufacture_date, Expiry_date, Batch_no, Category_type,
                                 Quantity_in_Stock, Price)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (data.get('name'), data.get('brand'), data.get('dosage'),
                 data.get('description'), data.get('manufacture_date'),
                 data.get('expiry_date'), data.get('batch_no'),
                 data.get('category'), data.get('quantity'), data.get('price'))
        
        medicine_id = execute_query(query, params, fetch_all=False)
        return jsonify({'success': True, 'medicine_id': medicine_id}), 201
    except Exception as e:
        print(f"Error adding medicine: {e}")
        return jsonify({'success': False, 'error': 'Failed to add medicine'}), 500

@app.route('/api/medicines/<int:medicine_id>', methods=['PUT'])
def update_medicine(medicine_id):
    if session.get('role') != 'supplier':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    data = request.json
    try:
        query = """
            UPDATE Medicine 
            SET Medicine_name = %s, Brand_Name = %s, Dosage = %s, 
                Description = %s, Price = %s, Quantity_in_Stock = %s
            WHERE Medicine_id = %s
        """
        params = (data.get('name'), data.get('brand'), data.get('dosage'),
                 data.get('description'), data.get('price'), 
                 data.get('quantity'), medicine_id)
        
        execute_query(query, params, fetch_all=False)
        return jsonify({'success': True}), 200
    except Exception as e:
        print(f"Error updating medicine: {e}")
        return jsonify({'success': False, 'error': 'Failed to update medicine'}), 500

# ==================== Invoice Routes ====================

@app.route('/api/invoices', methods=['GET'])
def get_invoices():
    try:
        user_id = session.get('user_id')
        role = session.get('role')
        
        if role == 'patient':
            # Get patient_id from user_id
            patient_query = "SELECT Patient_id FROM Patient WHERE User_id = %s"
            patient = execute_query(patient_query, (user_id,), fetch_one=True, fetch_all=False)
            if patient:
                query = "SELECT * FROM Invoice WHERE Patient_id = %s ORDER BY Invoice_date DESC"
                invoices = execute_query(query, (patient['Patient_id'],))
            else:
                invoices = []
        else:
            # All invoices for doctors and suppliers
            query = "SELECT i.*, p.Fname, p.Lname FROM Invoice i JOIN Patient p ON i.Patient_id = p.Patient_id ORDER BY i.Invoice_date DESC"
            invoices = execute_query(query)
        
        return jsonify({'success': True, 'invoices': invoices}), 200
    except Exception as e:
        print(f"Error loading invoices: {e}")
        return jsonify({'success': False, 'error': 'Failed to load invoices'}), 500

@app.route('/api/invoices/<int:invoice_id>', methods=['GET'])
def get_invoice_details(invoice_id):
    try:
        query = """
            SELECT im.*, m.Medicine_name, m.Brand_Name
            FROM Invoice_Medicine im
            JOIN Medicine m ON im.Medicine_id = m.Medicine_id
            WHERE im.Invoice_id = %s
        """
        items = execute_query(query, (invoice_id,))
        return jsonify({'success': True, 'items': items}), 200
    except Exception as e:
        print(f"Error loading invoice details: {e}")
        return jsonify({'success': False, 'error': 'Failed to load invoice details'}), 500

@app.route('/api/invoices', methods=['POST'])
def create_invoice():
    """Create invoice using stored procedure - requires prescription"""
    data = request.json
    
    try:
        # Get patient_id from session
        user_id = session.get('user_id')
        patient_query = "SELECT Patient_id FROM Patient WHERE User_id = %s"
        patient = execute_query(patient_query, (user_id,), fetch_one=True, fetch_all=False)
        
        if not patient:
            return jsonify({'success': False, 'error': 'Patient profile not found'}), 404
        
        patient_id = patient['Patient_id']
        prescription_id = data.get('prescription_id')
        medicine_id = data.get('medicine_id')
        quantity = data.get('quantity', 1)
        discount = data.get('discount', 0.00)
        
        if not prescription_id:
            return jsonify({'success': False, 'error': 'Prescription required to purchase medicine'}), 400
        
        # Call stored procedure with prescription
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.callproc('process_invoice', [patient_id, prescription_id, medicine_id, quantity, discount])
                result = cursor.fetchone()
                
        return jsonify({'success': True, 'invoice': result}), 201
    except Exception as e:
        print(f"Error creating invoice: {e}")
        error_msg = str(e)
        if 'prescription' in error_msg.lower():
            return jsonify({'success': False, 'error': error_msg}), 400
        return jsonify({'success': False, 'error': 'Failed to create invoice. Check stock availability.'}), 500

# ==================== Prescription Routes ====================

@app.route('/api/prescriptions', methods=['GET'])
def get_prescriptions():
    """Get prescriptions based on role"""
    try:
        user_id = session.get('user_id')
        role = session.get('role')
        
        if role == 'doctor':
            # Get doctor_id
            doctor_query = "SELECT Doctor_id FROM Doctor WHERE User_id = %s"
            doctor = execute_query(doctor_query, (user_id,), fetch_one=True, fetch_all=False)
            if doctor:
                query = """
                    SELECT p.*, pat.Fname, pat.Lname, m.Medicine_name, m.Brand_Name
                    FROM Prescription p
                    JOIN Patient pat ON p.Patient_id = pat.Patient_id
                    JOIN Medicine m ON p.Medicine_id = m.Medicine_id
                    WHERE p.Doctor_id = %s
                    ORDER BY p.Prescribed_date DESC
                """
                prescriptions = execute_query(query, (doctor['Doctor_id'],))
            else:
                prescriptions = []
        elif role == 'patient':
            # Get patient_id
            patient_query = "SELECT Patient_id FROM Patient WHERE User_id = %s"
            patient = execute_query(patient_query, (user_id,), fetch_one=True, fetch_all=False)
            if patient:
                query = """
                    SELECT p.*, d.Doctor_Name, m.Medicine_name, m.Brand_Name, m.Price
                    FROM Prescription p
                    JOIN Doctor d ON p.Doctor_id = d.Doctor_id
                    JOIN Medicine m ON p.Medicine_id = m.Medicine_id
                    WHERE p.Patient_id = %s
                    ORDER BY p.Prescribed_date DESC
                """
                prescriptions = execute_query(query, (patient['Patient_id'],))
            else:
                prescriptions = []
        else:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 403
            
        return jsonify({'success': True, 'prescriptions': prescriptions}), 200
    except Exception as e:
        print(f"Error loading prescriptions: {e}")
        return jsonify({'success': False, 'error': 'Failed to load prescriptions'}), 500

@app.route('/api/prescriptions', methods=['POST'])
def create_prescription():
    """Create a new prescription (doctors only)"""
    if session.get('role') != 'doctor':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    data = request.json
    try:
        # Get doctor_id from session
        user_id = session.get('user_id')
        doctor_query = "SELECT Doctor_id FROM Doctor WHERE User_id = %s"
        doctor = execute_query(doctor_query, (user_id,), fetch_one=True, fetch_all=False)
        
        if not doctor:
            return jsonify({'success': False, 'error': 'Doctor profile not found'}), 404
        
        query = """
            INSERT INTO Prescription (Doctor_id, Patient_id, Medicine_id, Dosage_instructions, Quantity, Notes)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        params = (doctor['Doctor_id'], data.get('patient_id'), data.get('medicine_id'),
                 data.get('dosage_instructions'), data.get('quantity'), data.get('notes', ''))
        
        prescription_id = execute_query(query, params, fetch_all=False)
        return jsonify({'success': True, 'prescription_id': prescription_id}), 201
    except Exception as e:
        print(f"Error creating prescription: {e}")
        return jsonify({'success': False, 'error': 'Failed to create prescription'}), 500

# ==================== Patient Routes ====================

@app.route('/api/patients', methods=['GET'])
def get_patients():
    if session.get('role') not in ['doctor', 'supplier']:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    try:
        query = "SELECT * FROM Patient ORDER BY Lname, Fname"
        patients = execute_query(query)
        return jsonify({'success': True, 'patients': patients}), 200
    except Exception as e:
        print(f"Error loading patients: {e}")
        return jsonify({'success': False, 'error': 'Failed to load patients'}), 500

@app.route('/api/patients/<int:patient_id>/spending', methods=['GET'])
def get_patient_spending(patient_id):
    """Get patient total spending using stored function"""
    try:
        query = "SELECT calculate_patient_spending(%s) as total_spending"
        result = execute_query(query, (patient_id,), fetch_one=True, fetch_all=False)
        return jsonify({'success': True, 'spending': result}), 200
    except Exception as e:
        print(f"Error calculating patient spending: {e}")
        return jsonify({'success': False, 'error': 'Failed to calculate spending'}), 500

# ==================== Supplier Routes ====================

@app.route('/api/suppliers', methods=['GET'])
def get_suppliers():
    try:
        query = "SELECT * FROM Supplier ORDER BY Supplier_Name"
        suppliers = execute_query(query)
        return jsonify({'success': True, 'suppliers': suppliers}), 200
    except Exception as e:
        print(f"Error loading suppliers: {e}")
        return jsonify({'success': False, 'error': 'Failed to load suppliers'}), 500

@app.route('/api/medicine-suppliers', methods=['POST'])
def add_medicine_supplier():
    """Record medicine supply"""
    if session.get('role') != 'supplier':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    data = request.json
    try:
        # Get supplier_id from session
        user_id = session.get('user_id')
        supplier_query = "SELECT Supplier_id FROM Supplier WHERE User_id = %s"
        supplier = execute_query(supplier_query, (user_id,), fetch_one=True, fetch_all=False)
        
        if not supplier:
            return jsonify({'success': False, 'error': 'Supplier profile not found'}), 404
        
        query = """
            INSERT INTO Medicine_Supplier (Medicine_id, Supplier_id, Quantity_supplied)
            VALUES (%s, %s, %s)
        """
        params = (data.get('medicine_id'), supplier['Supplier_id'], data.get('quantity'))
        execute_query(query, params, fetch_all=False)
        
        # Update medicine stock
        update_query = """
            UPDATE Medicine 
            SET Quantity_in_Stock = Quantity_in_Stock + %s
            WHERE Medicine_id = %s
        """
        execute_query(update_query, (data.get('quantity'), data.get('medicine_id')), fetch_all=False)
        
        return jsonify({'success': True}), 201
    except Exception as e:
        print(f"Error recording medicine supply: {e}")
        return jsonify({'success': False, 'error': 'Failed to record supply'}), 500

# ==================== Payment Routes ====================

@app.route('/api/payments', methods=['GET'])
def get_payments():
    try:
        query = "SELECT * FROM Payment ORDER BY Payment_date DESC"
        payments = execute_query(query)
        return jsonify({'success': True, 'payments': payments}), 200
    except Exception as e:
        print(f"Error loading payments: {e}")
        return jsonify({'success': False, 'error': 'Failed to load payments'}), 500

@app.route('/api/payments', methods=['POST'])
def create_payment():
    data = request.json
    try:
        query = """
            INSERT INTO Payment (Payment_mode, Amount, Status, Invoice_id)
            VALUES (%s, %s, %s, %s)
        """
        params = (data.get('mode'), data.get('amount'), 
                 data.get('status', 'pending'), data.get('invoice_id'))
        
        payment_id = execute_query(query, params, fetch_all=False)
        return jsonify({'success': True, 'payment_id': payment_id}), 201
    except Exception as e:
        print(f"Error creating payment: {e}")
        return jsonify({'success': False, 'error': 'Failed to create payment'}), 500

# ==================== Statistics Routes ====================

@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        stats = {}
        
        # Total medicines
        query = "SELECT COUNT(*) as count FROM Medicine"
        result = execute_query(query, fetch_one=True, fetch_all=False)
        stats['total_medicines'] = result['count']
        
        # Total patients
        query = "SELECT COUNT(*) as count FROM Patient"
        result = execute_query(query, fetch_one=True, fetch_all=False)
        stats['total_patients'] = result['count']
        
        # Total invoices
        query = "SELECT COUNT(*) as count FROM Invoice"
        result = execute_query(query, fetch_one=True, fetch_all=False)
        stats['total_invoices'] = result['count']
        
        # Total revenue
        query = "SELECT COALESCE(SUM(Total_Amount), 0) as revenue FROM Invoice"
        result = execute_query(query, fetch_one=True, fetch_all=False)
        stats['total_revenue'] = float(result['revenue'])
        
        # Low stock medicines
        query = "SELECT COUNT(*) as count FROM Medicine WHERE Quantity_in_Stock < 10"
        result = execute_query(query, fetch_one=True, fetch_all=False)
        stats['low_stock_count'] = result['count']
        
        return jsonify({'success': True, 'stats': stats}), 200
    except Exception as e:
        print(f"Error loading stats: {e}")
        return jsonify({'success': False, 'error': 'Failed to load statistics'}), 500

if __name__ == '__main__':
    # Print database configuration on startup
    from backend.database import DB_CONFIG
    print("=" * 60)
    print("Pharmacy Management System Starting")
    print("=" * 60)
    print(f"Database: {DB_CONFIG.get('database', 'N/A')}")
    print(f"Host: {DB_CONFIG.get('host', 'N/A')}")
    print(f"User: {DB_CONFIG.get('user', 'N/A')}")
    print("=" * 60)
    print("Make sure you're connecting to the correct database!")
    print("=" * 60)
    
    # Debug mode should be disabled in production
    debug_mode = os.getenv('FLASK_ENV', 'production') == 'development'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)
