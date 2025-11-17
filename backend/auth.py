import bcrypt
from backend.database import execute_query

def hash_password(password):
    """Hash a password using bcrypt"""
    # Generate salt and hash password
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(password, hashed_password):
    """Verify a password against its hash"""
    password_bytes = password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)

def register_user(username, password, role):
    """Register a new user"""
    try:
        password_hash = hash_password(password)
        query = "INSERT INTO Users (Username, Password_hash, Role) VALUES (%s, %s, %s)"
        user_id = execute_query(query, (username, password_hash, role), fetch_all=False)
        return {'success': True, 'user_id': user_id}
    except Exception as e:
        # Log the actual error for debugging
        print(f"Registration error: {e}")
        # Don't expose internal error details
        return {'success': False, 'error': 'Registration failed. Username may already exist.'}

def login_user(username, password):
    """Authenticate a user"""
    try:
        # Get user with password hash
        query = "SELECT User_id, Username, Role, Password_hash FROM Users WHERE Username = %s"
        user = execute_query(query, (username,), fetch_one=True, fetch_all=False)
        
        if user and verify_password(password, user['Password_hash']):
            # Remove password hash from returned data
            user_data = {
                'User_id': user['User_id'],
                'Username': user['Username'],
                'Role': user['Role']
            }
            return {'success': True, 'user': user_data}
        return {'success': False, 'error': 'Invalid credentials'}
    except Exception as e:
        # Log the actual error for debugging
        print(f"Login error: {e}")
        return {'success': False, 'error': 'Authentication error'}

def get_user_profile(user_id, role):
    """Get user profile based on role"""
    try:
        if role == 'patient':
            query = """
                SELECT p.*, u.Username, u.Role
                FROM Patient p 
                JOIN Users u ON p.User_id = u.User_id 
                WHERE p.User_id = %s
            """
        elif role == 'doctor':
            query = """
                SELECT d.*, u.Username, u.Role
                FROM Doctor d 
                JOIN Users u ON d.User_id = u.User_id 
                WHERE d.User_id = %s
            """
        elif role == 'supplier':
            query = """
                SELECT s.*, u.Username, u.Role
                FROM Supplier s 
                JOIN Users u ON s.User_id = u.User_id 
                WHERE s.User_id = %s
            """
        else:
            return None
            
        return execute_query(query, (user_id,), fetch_one=True, fetch_all=False)
    except Exception as e:
        print(f"Error getting profile: {e}")
        return None

def create_profile(user_id, role, data):
    """Create profile after user registration"""
    try:
        # Helper function to convert empty strings to None for optional fields
        def get_optional_field(field_name):
            value = data.get(field_name)
            # Return None if value is None, empty string, or just whitespace
            return value if value and value.strip() else None
        
        if role == 'patient':
            query = """
                INSERT INTO Patient (User_id, Fname, Minit, Lname, Country, State, City, Street, Bdate, Email)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            params = (user_id, data.get('fname'), data.get('minit', ''), data.get('lname'),
                     data.get('country'), data.get('state'), data.get('city'),
                     data.get('street'), data.get('bdate'), get_optional_field('email'))
        elif role == 'doctor':
            query = """
                INSERT INTO Doctor (User_id, Doctor_Name, Specialization, Email)
                VALUES (%s, %s, %s, %s)
            """
            params = (user_id, data.get('name'), data.get('specialization'), get_optional_field('email'))
        elif role == 'supplier':
            query = """
                INSERT INTO Supplier (User_id, Supplier_Name, Email, Current_location, Company_Name)
                VALUES (%s, %s, %s, %s, %s)
            """
            params = (user_id, data.get('name'), get_optional_field('email'),
                     data.get('location'), data.get('company'))
        else:
            return False
            
        execute_query(query, params, fetch_all=False)
        return True
    except Exception as e:
        print(f"Error creating profile: {e}")
        return False
