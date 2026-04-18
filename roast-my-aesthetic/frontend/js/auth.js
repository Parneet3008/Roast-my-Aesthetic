/**
 * Auth Page Logic — Login & Signup
 */

const loginTab = document.getElementById('loginTab');
const signupTab = document.getElementById('signupTab');
const loginForm = document.getElementById('loginForm');
const signupForm = document.getElementById('signupForm');
const authError = document.getElementById('authError');

// Check if already logged in
const existingToken = localStorage.getItem('roast_token');
if (existingToken) {
    window.location.href = '/';
}

// Tab switching
loginTab.addEventListener('click', () => {
    loginTab.classList.add('active');
    signupTab.classList.remove('active');
    loginForm.style.display = 'block';
    signupForm.style.display = 'none';
    authError.style.display = 'none';
});

signupTab.addEventListener('click', () => {
    signupTab.classList.add('active');
    loginTab.classList.remove('active');
    signupForm.style.display = 'block';
    loginForm.style.display = 'none';
    authError.style.display = 'none';
});

function showError(msg) {
    authError.textContent = msg;
    authError.style.display = 'block';
}

// Login
loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    authError.style.display = 'none';
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;

    try {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Login failed');

        localStorage.setItem('roast_token', data.token);
        localStorage.setItem('roast_user', JSON.stringify(data.user));
        window.location.href = '/';
    } catch (err) {
        showError(err.message);
    }
});

// Signup
signupForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    authError.style.display = 'none';
    const username = document.getElementById('signupUsername').value;
    const email = document.getElementById('signupEmail').value;
    const password = document.getElementById('signupPassword').value;

    try {
        const res = await fetch('/api/auth/signup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Signup failed');

        localStorage.setItem('roast_token', data.token);
        localStorage.setItem('roast_user', JSON.stringify(data.user));
        window.location.href = '/';
    } catch (err) {
        showError(err.message);
    }
});
