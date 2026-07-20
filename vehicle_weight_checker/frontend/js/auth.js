// Authentication functions

function toggleForm(e) {
    e.preventDefault();
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');
    
    loginForm.classList.toggle('active');
    registerForm.classList.toggle('active');
}

// Handle login
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginFormElement');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
    
    const registerForm = document.getElementById('registerFormElement');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }
    
    // Redirect if already logged in
    if (isLoggedIn()) {
        window.location.href = 'pages/dashboard.html';
    }
});

async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    const result = await apiCall('/auth/login', 'POST', {
        email,
        password
    });
    
    if (result.success) {
        // Save token and user data
        localStorage.setItem('token', result.data.token);
        localStorage.setItem('userData', JSON.stringify(result.data.user));
        
        // Redirect to dashboard
        window.location.href = 'pages/dashboard.html';
    } else {
        showMessage(result.error || 'Login gagal', 'error');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const name = document.getElementById('registerName').value;
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    const password_confirm = document.getElementById('registerPasswordConfirm').value;
    
    // Validation
    if (password !== password_confirm) {
        showMessage('Password tidak cocok', 'error');
        return;
    }
    
    if (password.length < 6) {
        showMessage('Password minimal 6 karakter', 'error');
        return;
    }
    
    const result = await apiCall('/auth/register', 'POST', {
        name,
        email,
        password
    });
    
    if (result.success) {
        showMessage('Akun berhasil dibuat! Silakan login.', 'success');
        
        // Reset form
        document.getElementById('registerFormElement').reset();
        
        // Switch to login form
        setTimeout(() => {
            document.getElementById('loginForm').classList.add('active');
            document.getElementById('registerForm').classList.remove('active');
        }, 2000);
    } else {
        showMessage(result.error || 'Registrasi gagal', 'error');
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('userData');
    window.location.href = '../index.html';
}
