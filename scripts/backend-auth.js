
// Backend Authentication Handler for Flask API
class BackendAuthManager {
    constructor() {
        this.apiBase = '/api';
        this.setupEventHandlers();
    }

    setupEventHandlers() {
        // Password visibility toggles
        this.setupPasswordToggles();
        
        // Form validation
        this.setupFormValidation();
        
        // Real-time validation
        this.setupRealTimeValidation();
    }

    setupPasswordToggles() {
        const toggleButtons = document.querySelectorAll('.password-toggle');
        toggleButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                const input = button.parentElement.querySelector('.form-input');
                const icon = button.querySelector('i');
                
                if (input.type === 'password') {
                    input.type = 'text';
                    icon.classList.remove('fa-eye');
                    icon.classList.add('fa-eye-slash');
                } else {
                    input.type = 'password';
                    icon.classList.remove('fa-eye-slash');
                    icon.classList.add('fa-eye');
                }
            });
        });
    }

    setupFormValidation() {
        const loginForm = document.getElementById('loginForm');
        const signupForm = document.getElementById('signupForm');

        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        if (signupForm) {
            signupForm.addEventListener('submit', (e) => this.handleSignup(e));
        }
    }

    setupRealTimeValidation() {
        const inputs = document.querySelectorAll('.form-input');
        
        inputs.forEach(input => {
            input.addEventListener('blur', () => this.validateField(input));
            input.addEventListener('input', () => this.clearErrors(input));
            
            // Special handling for password strength
            if (input.id === 'password') {
                input.addEventListener('input', () => this.updatePasswordStrength(input.value));
            }
            
            // Special handling for confirm password
            if (input.id === 'confirmPassword') {
                input.addEventListener('input', () => this.validatePasswordMatch());
            }
        });
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const form = e.target;
        const formData = new FormData(form);
        const submitBtn = form.querySelector('button[type="submit"]');
        
        // Show loading state
        this.setButtonLoading(submitBtn, true);
        
        const loginData = {
            email: formData.get('email'),
            password: formData.get('password'),
            remember: formData.get('remember') === 'on'
        };
        
        console.log('Login data being sent:', loginData); // Debug log
        
        try {
            const response = await fetch(`${this.apiBase}/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(loginData)
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showMessage('Login successful! Redirecting...', 'success');
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 1000);
            } else {
                this.showMessage(data.message, 'error');
            }
        } catch (error) {
            this.showMessage('Network error. Please try again.', 'error');
        } finally {
            this.setButtonLoading(submitBtn, false);
        }
    }

    async handleSignup(e) {
        e.preventDefault();
        
        const form = e.target;
        const formData = new FormData(form);
        const submitBtn = form.querySelector('button[type="submit"]');
        
        // Validate passwords match
        if (formData.get('password') !== formData.get('confirmPassword')) {
            this.showFieldError('confirmPassword', 'Passwords do not match');
            return;
        }
        
        // Show loading state
        this.setButtonLoading(submitBtn, true);
        
        const signupData = {
            firstName: formData.get('firstName'),
            lastName: formData.get('lastName'),
            email: formData.get('email'),
            password: formData.get('password')
        };
        
        console.log('Signup data being sent:', signupData); // Debug log
        
        try {
            const response = await fetch(`${this.apiBase}/signup`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(signupData)
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showMessage('Account created successfully! Redirecting to login...', 'success');
                setTimeout(() => {
                    window.location.href = '/login';
                }, 1500);
            } else {
                this.showMessage(data.message, 'error');
            }
        } catch (error) {
            this.showMessage('Network error. Please try again.', 'error');
        } finally {
            this.setButtonLoading(submitBtn, false);
        }
    }

    validateField(input) {
        const value = input.value.trim();
        const fieldName = input.name;
        
        this.clearErrors(input);
        
        switch (fieldName) {
            case 'email':
                if (!this.isValidEmail(value)) {
                    this.showFieldError(fieldName, 'Please enter a valid email address');
                }
                break;
            case 'password':
                if (value.length < 8) {
                    this.showFieldError(fieldName, 'Password must be at least 8 characters long');
                }
                break;
            case 'firstName':
            case 'lastName':
                if (value.length < 2) {
                    this.showFieldError(fieldName, 'Name must be at least 2 characters long');
                }
                break;
        }
    }

    validatePasswordMatch() {
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;
        
        if (confirmPassword && password !== confirmPassword) {
            this.showFieldError('confirmPassword', 'Passwords do not match');
        } else {
            this.clearErrors(document.getElementById('confirmPassword'));
        }
    }

    updatePasswordStrength(password) {
        const strengthElement = document.getElementById('passwordStrength');
        if (!strengthElement) return;
        
        const strength = this.calculatePasswordStrength(password);
        const strengthBar = strengthElement.querySelector('.strength-fill');
        const strengthText = strengthElement.querySelector('.strength-text');
        
        strengthBar.style.width = `${strength.percentage}%`;
        strengthBar.className = `strength-fill strength-${strength.level}`;
        strengthText.textContent = strength.text;
    }

    calculatePasswordStrength(password) {
        let score = 0;
        
        if (password.length >= 8) score += 25;
        if (password.length >= 12) score += 25;
        if (/[a-z]/.test(password)) score += 15;
        if (/[A-Z]/.test(password)) score += 15;
        if (/[0-9]/.test(password)) score += 10;
        if (/[^A-Za-z0-9]/.test(password)) score += 10;
        
        if (score < 30) return { level: 'weak', text: 'Weak', percentage: score };
        if (score < 60) return { level: 'medium', text: 'Medium', percentage: score };
        if (score < 90) return { level: 'strong', text: 'Strong', percentage: score };
        return { level: 'very-strong', text: 'Very Strong', percentage: score };
    }

    isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }

    showFieldError(fieldName, message) {
        const errorElement = document.getElementById(`${fieldName}Error`);
        const inputElement = document.getElementById(fieldName);
        
        if (errorElement) {
            errorElement.textContent = message;
            errorElement.style.display = 'block';
        }
        
        if (inputElement) {
            inputElement.classList.add('error');
        }
    }

    clearErrors(input) {
        const fieldName = input.name || input.id;
        const errorElement = document.getElementById(`${fieldName}Error`);
        
        if (errorElement) {
            errorElement.textContent = '';
            errorElement.style.display = 'none';
        }
        
        input.classList.remove('error');
    }

    showMessage(message, type) {
        // Create or update message element
        let messageElement = document.getElementById('authMessage');
        
        if (!messageElement) {
            messageElement = document.createElement('div');
            messageElement.id = 'authMessage';
            messageElement.className = 'auth-message';
            
            const form = document.querySelector('.form');
            form.insertBefore(messageElement, form.firstChild);
        }
        
        messageElement.textContent = message;
        messageElement.className = `auth-message ${type}`;
        messageElement.style.display = 'block';
        
        // Auto-hide success messages
        if (type === 'success') {
            setTimeout(() => {
                messageElement.style.display = 'none';
            }, 3000);
        }
    }

    setButtonLoading(button, isLoading) {
        const btnText = button.querySelector('.btn-text');
        const btnLoader = button.querySelector('.btn-loader');
        
        if (isLoading) {
            btnText.style.display = 'none';
            btnLoader.style.display = 'flex';
            button.disabled = true;
        } else {
            btnText.style.display = 'block';
            btnLoader.style.display = 'none';
            button.disabled = false;
        }
    }
}

// Initialize authentication manager
function initializeBackendAuth(formType) {
    window.authManager = new BackendAuthManager();
    console.log(`Backend auth initialized for ${formType} form`);
}

// Export for global usage
window.initializeBackendAuth = initializeBackendAuth;
