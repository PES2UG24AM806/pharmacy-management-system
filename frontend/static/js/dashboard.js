// API Base URL
const API_URL = window.location.origin;

let currentUser = null;
let currentRole = null;

// Initialize dashboard
async function initDashboard() {
    await loadProfile();
    await loadStats();
    setupRoleBasedUI();
    loadMedicines();
}

// Load user profile
async function loadProfile() {
    try {
        const response = await fetch(`${API_URL}/api/profile`);
        const result = await response.json();
        
        if (result.success) {
            currentUser = result.profile;
            currentRole = result.profile.Role;
            console.log('User profile loaded:', currentUser);
            console.log('User role:', currentRole);
            
            // Update user info in navbar
            const userName = currentUser.Fname || currentUser.Doctor_Name || currentUser.Supplier_Name || currentUser.Username;
            document.getElementById('userInfo').textContent = `${userName} (${currentRole})`;
        } else {
            console.error('Failed to load profile:', result.error);
            window.location.href = '/';
        }
    } catch (error) {
        console.error('Error loading profile:', error);
        window.location.href = '/';
    }
}

// Setup role-based UI
function setupRoleBasedUI() {
    console.log('Setting up UI for role:', currentRole);
    
    // Helper function to safely set display
    function setDisplay(id, display) {
        const element = document.getElementById(id);
        if (element) {
            element.style.display = display;
        } else {
            console.warn('Element not found:', id);
        }
    }
    
    // Hide all by default, then show based on role
    setDisplay('navMedicines', 'none');
    setDisplay('navInvoices', 'none');
    setDisplay('navPrescriptions', 'none');
    setDisplay('navPatients', 'none');
    setDisplay('navSuppliers', 'none');
    setDisplay('navPayments', 'none');
    setDisplay('btnAddMedicine', 'none');
    setDisplay('btnCreatePrescription', 'none');
    
    if (currentRole === 'patient') {
        // Patients: can view prescriptions and buy prescribed medicines
        console.log('Configuring patient dashboard');
        setDisplay('navPrescriptions', 'block');
        setDisplay('navInvoices', 'block');
    } else if (currentRole === 'doctor') {
        // Doctors: can prescribe medicines and view patients
        console.log('Configuring doctor dashboard');
        setDisplay('navPrescriptions', 'block');
        setDisplay('navPatients', 'block');
        setDisplay('navMedicines', 'block');
        setDisplay('btnCreatePrescription', 'block');
    } else if (currentRole === 'supplier') {
        // Suppliers: can supply medicines
        console.log('Configuring supplier dashboard');
        setDisplay('navMedicines', 'block');
        setDisplay('navSuppliers', 'block');
        setDisplay('btnAddMedicine', 'block');
    }
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch(`${API_URL}/api/stats`);
        const result = await response.json();
        
        if (result.success) {
            const stats = result.stats;
            document.getElementById('statMedicines').textContent = stats.total_medicines;
            document.getElementById('statPatients').textContent = stats.total_patients;
            document.getElementById('statInvoices').textContent = stats.total_invoices;
            document.getElementById('statRevenue').textContent = `$${stats.total_revenue.toFixed(2)}`;
        }
    } catch (error) {
        console.error('Error loading stats:', error);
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

// Navigation - defined later after prescription functions


// Logout
async function handleLogout() {
    try {
        await fetch(`${API_URL}/api/logout`, { method: 'POST' });
        window.location.href = '/';
    } catch (error) {
        console.error('Logout error:', error);
        window.location.href = '/';
    }
}

// ==================== Medicines ====================

async function loadMedicines() {
    try {
        const response = await fetch(`${API_URL}/api/medicines`);
        const result = await response.json();
        
        if (result.success) {
            const tbody = document.getElementById('medicinesTableBody');
            
            if (result.medicines.length === 0) {
                tbody.innerHTML = '<tr><td colspan="9">No medicines found</td></tr>';
                return;
            }
            
            tbody.innerHTML = result.medicines.map(med => {
                const isExpired = new Date(med.Expiry_date) < new Date();
                const isLowStock = med.Quantity_in_Stock < 10;
                
                return `
                    <tr>
                        <td>${med.Medicine_id}</td>
                        <td>${med.Medicine_name}</td>
                        <td>${med.Brand_Name}</td>
                        <td>${med.Dosage}</td>
                        <td>${med.Category_type || 'N/A'}</td>
                        <td class="${isLowStock ? 'low-stock' : ''}">${med.Quantity_in_Stock}</td>
                        <td>$${parseFloat(med.Price).toFixed(2)}</td>
                        <td class="${isExpired ? 'expired' : ''}">${med.Expiry_date}</td>
                        <td>
                            <div class="action-buttons">
                                <button class="btn btn-info" onclick="viewMedicineDetails(${med.Medicine_id})">View</button>
                            </div>
                        </td>
                    </tr>
                `;
            }).join('');
        }
    } catch (error) {
        console.error('Error loading medicines:', error);
    }
}

function showAddMedicineForm() {
    document.getElementById('addMedicineForm').style.display = 'block';
}

function hideAddMedicineForm() {
    document.getElementById('addMedicineForm').style.display = 'none';
}

async function handleAddMedicine(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = {
        name: formData.get('name'),
        brand: formData.get('brand'),
        dosage: formData.get('dosage'),
        description: formData.get('description'),
        manufacture_date: formData.get('manufacture_date'),
        expiry_date: formData.get('expiry_date'),
        batch_no: formData.get('batch_no'),
        category: formData.get('category'),
        quantity: parseInt(formData.get('quantity')),
        price: parseFloat(formData.get('price'))
    };
    
    try {
        const response = await fetch(`${API_URL}/api/medicines`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Medicine added successfully!', 'success');
            hideAddMedicineForm();
            event.target.reset();
            loadMedicines();
        } else {
            showMessage(result.error || 'Failed to add medicine', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
        console.error('Error adding medicine:', error);
    }
}

function viewMedicineDetails(medicineId) {
    // Simple alert for now - could be enhanced with a modal
    fetch(`${API_URL}/api/medicines/${medicineId}`)
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                const med = result.medicine;
                alert(`Medicine Details:\n\nName: ${med.Medicine_name}\nBrand: ${med.Brand_Name}\nDosage: ${med.Dosage}\nDescription: ${med.Description}\nBatch: ${med.Batch_no}\nStock: ${med.Quantity_in_Stock}\nPrice: $${med.Price}`);
            }
        });
}

// ==================== Invoices ====================

async function loadInvoices() {
    try {
        const response = await fetch(`${API_URL}/api/invoices`);
        const result = await response.json();
        
        if (result.success) {
            const tbody = document.getElementById('invoicesTableBody');
            
            if (result.invoices.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6">No invoices found</td></tr>';
                return;
            }
            
            tbody.innerHTML = result.invoices.map(inv => `
                <tr>
                    <td>${inv.Invoice_id}</td>
                    <td>${inv.Invoice_date}</td>
                    <td>${inv.Fname ? inv.Fname + ' ' + inv.Lname : 'N/A'}</td>
                    <td>$${parseFloat(inv.Total_Amount).toFixed(2)}</td>
                    <td>${inv.Quantity}</td>
                    <td>
                        <button class="btn btn-info" onclick="viewInvoiceDetails(${inv.Invoice_id})">Details</button>
                    </td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading invoices:', error);
    }
}

async function showCreateInvoiceForm() {
    document.getElementById('createInvoiceForm').style.display = 'block';
    
    // Load medicines into select
    try {
        const response = await fetch(`${API_URL}/api/medicines`);
        const result = await response.json();
        
        if (result.success) {
            const select = document.getElementById('invoiceMedicineSelect');
            select.innerHTML = '<option value="">Select a medicine</option>' +
                result.medicines.map(med => 
                    `<option value="${med.Medicine_id}">${med.Medicine_name} - ${med.Brand_Name} ($${med.Price})</option>`
                ).join('');
        }
    } catch (error) {
        console.error('Error loading medicines:', error);
    }
}

function hideCreateInvoiceForm() {
    document.getElementById('createInvoiceForm').style.display = 'none';
}

async function handleCreateInvoice(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = {
        medicine_id: parseInt(formData.get('medicine_id')),
        quantity: parseInt(formData.get('quantity')),
        discount: parseFloat(formData.get('discount'))
    };
    
    try {
        const response = await fetch(`${API_URL}/api/invoices`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Invoice created successfully!', 'success');
            hideCreateInvoiceForm();
            event.target.reset();
            loadInvoices();
            loadStats(); // Refresh stats
        } else {
            showMessage(result.error || 'Failed to create invoice', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
        console.error('Error creating invoice:', error);
    }
}

async function viewInvoiceDetails(invoiceId) {
    try {
        const response = await fetch(`${API_URL}/api/invoices/${invoiceId}`);
        const result = await response.json();
        
        if (result.success) {
            const items = result.items;
            let details = 'Invoice Items:\n\n';
            items.forEach(item => {
                details += `${item.Medicine_name} (${item.Brand_Name})\n`;
                details += `Quantity: ${item.Quantity}\n`;
                details += `Unit Price: $${parseFloat(item.Unit_price).toFixed(2)}\n`;
                details += `Discount: $${parseFloat(item.Discount).toFixed(2)}\n`;
                details += `Subtotal: $${parseFloat(item.Subtotal).toFixed(2)}\n\n`;
            });
            alert(details);
        }
    } catch (error) {
        console.error('Error loading invoice details:', error);
    }
}

// ==================== Patients ====================

async function loadPatients() {
    try {
        const response = await fetch(`${API_URL}/api/patients`);
        const result = await response.json();
        
        if (result.success) {
            const tbody = document.getElementById('patientsTableBody');
            
            if (result.patients.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6">No patients found</td></tr>';
                return;
            }
            
            tbody.innerHTML = result.patients.map(patient => `
                <tr>
                    <td>${patient.Patient_id}</td>
                    <td>${patient.Fname} ${patient.Lname}</td>
                    <td>${patient.Email}</td>
                    <td>${patient.City}, ${patient.State}, ${patient.Country}</td>
                    <td>${patient.Bdate}</td>
                    <td>
                        <button class="btn btn-info" onclick="viewPatientSpending(${patient.Patient_id})">Spending</button>
                    </td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading patients:', error);
    }
}

async function viewPatientSpending(patientId) {
    try {
        const response = await fetch(`${API_URL}/api/patients/${patientId}/spending`);
        const result = await response.json();
        
        if (result.success) {
            const spending = result.spending.total_spending;
            alert(`Total Patient Spending: $${parseFloat(spending).toFixed(2)}`);
        }
    } catch (error) {
        console.error('Error loading patient spending:', error);
    }
}

// ==================== Suppliers ====================

async function loadSuppliers() {
    try {
        const response = await fetch(`${API_URL}/api/suppliers`);
        const result = await response.json();
        
        if (result.success) {
            const tbody = document.getElementById('suppliersTableBody');
            
            if (result.suppliers.length === 0) {
                tbody.innerHTML = '<tr><td colspan="5">No suppliers found</td></tr>';
                return;
            }
            
            tbody.innerHTML = result.suppliers.map(supplier => `
                <tr>
                    <td>${supplier.Supplier_id}</td>
                    <td>${supplier.Supplier_Name}</td>
                    <td>${supplier.Company_Name}</td>
                    <td>${supplier.Email}</td>
                    <td>${supplier.Current_location}</td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading suppliers:', error);
    }
}

// ==================== Payments ====================

async function loadPayments() {
    try {
        const response = await fetch(`${API_URL}/api/payments`);
        const result = await response.json();
        
        if (result.success) {
            const tbody = document.getElementById('paymentsTableBody');
            
            if (result.payments.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6">No payments found</td></tr>';
                return;
            }
            
            tbody.innerHTML = result.payments.map(payment => `
                <tr>
                    <td>${payment.Payment_id}</td>
                    <td>${payment.Payment_date}</td>
                    <td>$${parseFloat(payment.Amount).toFixed(2)}</td>
                    <td>${payment.Payment_mode}</td>
                    <td>${payment.Status}</td>
                    <td>${payment.Invoice_id || 'N/A'}</td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading payments:', error);
    }
}

// ==================== Prescriptions ====================

async function loadPrescriptions() {
    try {
        const response = await fetch(`${API_URL}/api/prescriptions`);
        const result = await response.json();
        
        if (result.success) {
            const tbody = document.getElementById('prescriptionsTableBody');
            const theader = document.getElementById('prescriptionTableHeader');
            
            if (result.prescriptions.length === 0) {
                tbody.innerHTML = '<tr><td colspan="8">No prescriptions found</td></tr>';
                return;
            }
            
            // Set table headers based on role
            if (currentRole === 'doctor') {
                theader.innerHTML = `
                    <th>ID</th>
                    <th>Patient</th>
                    <th>Medicine</th>
                    <th>Quantity</th>
                    <th>Dosage Instructions</th>
                    <th>Date</th>
                    <th>Status</th>
                    <th>Notes</th>
                `;
                tbody.innerHTML = result.prescriptions.map(presc => `
                    <tr>
                        <td>${presc.Prescription_id}</td>
                        <td>${presc.Fname} ${presc.Lname}</td>
                        <td>${presc.Medicine_name} (${presc.Brand_Name})</td>
                        <td>${presc.Quantity}</td>
                        <td>${presc.Dosage_instructions}</td>
                        <td>${presc.Prescribed_date}</td>
                        <td><span class="status-${presc.Status}">${presc.Status}</span></td>
                        <td>${presc.Notes || '-'}</td>
                    </tr>
                `).join('');
            } else if (currentRole === 'patient') {
                theader.innerHTML = `
                    <th>ID</th>
                    <th>Doctor</th>
                    <th>Medicine</th>
                    <th>Quantity</th>
                    <th>Dosage Instructions</th>
                    <th>Price (est.)</th>
                    <th>Date</th>
                    <th>Status</th>
                    <th>Action</th>
                `;
                tbody.innerHTML = result.prescriptions.map(presc => {
                    const estimatedCost = (parseFloat(presc.Price) * presc.Quantity).toFixed(2);
                    const canBuy = presc.Status === 'pending';
                    return `
                        <tr>
                            <td>${presc.Prescription_id}</td>
                            <td>${presc.Doctor_Name}</td>
                            <td>${presc.Medicine_name} (${presc.Brand_Name})</td>
                            <td>${presc.Quantity}</td>
                            <td>${presc.Dosage_instructions}</td>
                            <td>$${estimatedCost}</td>
                            <td>${presc.Prescribed_date}</td>
                            <td><span class="status-${presc.Status}">${presc.Status}</span></td>
                            <td>
                                ${canBuy ? `<button class="btn btn-success" onclick="buyPrescription(${presc.Prescription_id}, ${presc.Medicine_id}, ${presc.Quantity})">Buy Now</button>` : '-'}
                            </td>
                        </tr>
                    `;
                }).join('');
            }
        }
    } catch (error) {
        console.error('Error loading prescriptions:', error);
    }
}

function showCreatePrescriptionForm() {
    document.getElementById('createPrescriptionForm').style.display = 'block';
    
    // Load patients and medicines
    loadPatientsForPrescription();
    loadMedicinesForPrescription();
}

function hideCreatePrescriptionForm() {
    document.getElementById('createPrescriptionForm').style.display = 'none';
}

async function loadPatientsForPrescription() {
    try {
        const response = await fetch(`${API_URL}/api/patients`);
        const result = await response.json();
        
        if (result.success) {
            const select = document.getElementById('prescriptionPatientSelect');
            select.innerHTML = '<option value="">Select a patient</option>' +
                result.patients.map(patient => 
                    `<option value="${patient.Patient_id}">${patient.Fname} ${patient.Lname} (${patient.Email})</option>`
                ).join('');
        }
    } catch (error) {
        console.error('Error loading patients:', error);
    }
}

async function loadMedicinesForPrescription() {
    try {
        const response = await fetch(`${API_URL}/api/medicines`);
        const result = await response.json();
        
        if (result.success) {
            const select = document.getElementById('prescriptionMedicineSelect');
            select.innerHTML = '<option value="">Select a medicine</option>' +
                result.medicines.map(med => 
                    `<option value="${med.Medicine_id}">${med.Medicine_name} - ${med.Brand_Name} (${med.Dosage})</option>`
                ).join('');
        }
    } catch (error) {
        console.error('Error loading medicines:', error);
    }
}

async function handleCreatePrescription(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = {
        patient_id: parseInt(formData.get('patient_id')),
        medicine_id: parseInt(formData.get('medicine_id')),
        quantity: parseInt(formData.get('quantity')),
        dosage_instructions: formData.get('dosage_instructions'),
        notes: formData.get('notes')
    };
    
    try {
        const response = await fetch(`${API_URL}/api/prescriptions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Prescription created successfully!', 'success');
            hideCreatePrescriptionForm();
            event.target.reset();
            loadPrescriptions();
        } else {
            showMessage(result.error || 'Failed to create prescription', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
        console.error('Error creating prescription:', error);
    }
}

async function buyPrescription(prescriptionId, medicineId, quantity) {
    if (!confirm('Do you want to purchase this prescribed medicine?')) {
        return;
    }
    
    const data = {
        prescription_id: prescriptionId,
        medicine_id: medicineId,
        quantity: quantity,
        discount: 0.00
    };
    
    try {
        const response = await fetch(`${API_URL}/api/invoices`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Medicine purchased successfully!', 'success');
            loadPrescriptions();
            loadInvoices();
            loadStats();
        } else {
            showMessage(result.error || 'Failed to purchase medicine', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
        console.error('Error buying prescription:', error);
    }
}

// Update showSection to load prescriptions
const originalShowSection = showSection;
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.content-section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Remove active class from all nav links
    document.querySelectorAll('.nav-links a').forEach(link => {
        link.classList.remove('active');
    });
    
    // Show selected section
    document.getElementById(sectionId).classList.add('active');
    
    // Add active class to clicked link
    if (event && event.target) {
        event.target.classList.add('active');
    }
    
    // Load data based on section
    if (sectionId === 'medicines') {
        loadMedicines();
    } else if (sectionId === 'invoices') {
        loadInvoices();
    } else if (sectionId === 'patients') {
        loadPatients();
    } else if (sectionId === 'suppliers') {
        loadSuppliers();
    } else if (sectionId === 'payments') {
        loadPayments();
    } else if (sectionId === 'prescriptions') {
        loadPrescriptions();
    }
}

// Initialize on page load
window.addEventListener('DOMContentLoaded', initDashboard);
