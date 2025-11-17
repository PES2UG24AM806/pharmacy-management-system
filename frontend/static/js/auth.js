// API Base URL
const API_URL = window.location.origin;

// Show/Hide forms
function showLogin() {
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('registerForm').style.display = 'none';
}

function showRegister() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('registerForm').style.display = 'block';
}

// Update role-specific fields
function updateRoleFields() {
    const role = document.getElementById('regRole').value;
    
    // Hide all role fields
    document.getElementById('patientFields').style.display = 'none';
    document.getElementById('doctorFields').style.display = 'none';
    document.getElementById('supplierFields').style.display = 'none';
    
    // Show selected role fields
    if (role === 'patient') {
        document.getElementById('patientFields').style.display = 'block';
    } else if (role === 'doctor') {
        document.getElementById('doctorFields').style.display = 'block';
    } else if (role === 'supplier') {
        document.getElementById('supplierFields').style.display = 'block';
    }
}

// Show message
function showMessage(text, type = 'success') {
    const messageEl = document.getElementById('message');
    messageEl.textContent = text;
    messageEl.className = `message ${type}`;
    messageEl.style.display = 'block';
    
    setTimeout(() => {
        messageEl.style.display = 'none';
    }, 4000);
}

// Handle Login
async function handleLogin(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = {
        username: formData.get('username'),
        password: formData.get('password')
    };
    
    try {
        const response = await fetch(`${API_URL}/api/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Login successful! Redirecting...', 'success');
            setTimeout(() => {
                window.location.href = '/dashboard.html';
            }, 1000);
        } else {
            showMessage(result.error || 'Login failed', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
        console.error('Login error:', error);
    }
}

// Handle Register
async function handleRegister(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const role = formData.get('role');
    
    const data = {
        username: formData.get('username'),
        password: formData.get('password'),
        role: role
    };
    
    // Add role-specific fields
    if (role === 'patient') {
        data.fname = formData.get('fname');
        data.lname = formData.get('lname');
        data.email = formData.get('email');
        data.bdate = formData.get('bdate');
        data.country = formData.get('country');
        data.state = formData.get('state');
        data.city = formData.get('city');
        data.street = '';
        data.minit = '';
    } else if (role === 'doctor') {
        data.name = formData.get('name');
        data.specialization = formData.get('specialization');
        data.email = formData.get('email');
    } else if (role === 'supplier') {
        data.name = formData.get('name');
        data.email = formData.get('email');
        data.company = formData.get('company');
        data.location = formData.get('location');
    }
    
    try {
        const response = await fetch(`${API_URL}/api/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Registration successful! Please login.', 'success');
            setTimeout(() => {
                showLogin();
                event.target.reset();
            }, 2000);
        } else {
            showMessage(result.error || 'Registration failed', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
        console.error('Registration error:', error);
    }
}
