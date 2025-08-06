// Dashboard JavaScript Module
class DashboardManager {
    constructor() {
        this.user = null;
        this.init();
    }

    async init() {
        await this.checkAuthentication();
        this.setupEventListeners();
        this.initializeUserInterface();
    }

    async checkAuthentication() {
        try {
            const response = await fetch('/api/user');
            const data = await response.json();
            
            if (data.success && data.user) {
                this.user = data.user;
                this.updateUserInterface();
            } else {
                // Redirect to login if not authenticated
                window.location.href = '/login';
                return;
            }
        } catch (error) {
            console.error('Authentication check failed:', error);
            window.location.href = '/login';
        }
    }

    setupEventListeners() {
        // User menu toggle
        const userMenuBtn = document.getElementById('userMenuBtn');
        const userDropdown = document.getElementById('userDropdown');
        
        if (userMenuBtn && userDropdown) {
            userMenuBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                userDropdown.classList.toggle('show');
            });
            
            // Close dropdown when clicking outside
            document.addEventListener('click', (e) => {
                if (!userMenuBtn.contains(e.target)) {
                    userDropdown.classList.remove('show');
                }
            });
        }

        // Logout functionality
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.handleLogout();
            });
        }

        // Feature buttons (coming soon alerts)
        const featureBtns = document.querySelectorAll('.feature-btn[disabled]');
        featureBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                this.showComingSoonAlert();
            });
        });

        // Action cards
        const startInterviewBtn = document.getElementById('startInterviewBtn');
        const chatbotBtn = document.getElementById('chatbotBtn');
        
        if (startInterviewBtn) {
            startInterviewBtn.addEventListener('click', () => {
                this.showComingSoonAlert('Interview Practice feature');
            });
        }
        
        if (chatbotBtn) {
            chatbotBtn.addEventListener('click', () => {
                this.showComingSoonAlert('Interview Chatbot feature');
            });
        }
    }

    updateUserInterface() {
        if (!this.user) return;

        // Update user name in the header
        const userNameElement = document.getElementById('userName');
        if (userNameElement) {
            userNameElement.textContent = `${this.user.firstName} ${this.user.lastName}`;
        }

        // Update welcome message
        const welcomeTitle = document.querySelector('.welcome-title');
        if (welcomeTitle) {
            welcomeTitle.textContent = `Ready to ace your next interview, ${this.user.firstName}?`;
        }
    }

    async handleLogout() {
        try {
            const response = await fetch('/api/logout', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Clear any local storage
                localStorage.removeItem('userPreferences');
                
                // Show success message briefly
                this.showNotification('Logged out successfully', 'success');
                
                // Redirect to login page
                setTimeout(() => {
                    window.location.href = '/login';
                }, 1000);
            } else {
                this.showNotification('Logout failed. Please try again.', 'error');
            }
        } catch (error) {
            console.error('Logout error:', error);
            this.showNotification('Logout failed. Please try again.', 'error');
        }
    }

    showComingSoonAlert(feature = 'This feature') {
        this.showNotification(`${feature} is coming soon! We're working hard to bring you the best AI-powered interview experience.`, 'info');
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        
        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            info: 'fas fa-info-circle',
            warning: 'fas fa-exclamation-triangle'
        };
        
        const colors = {
            success: { bg: '#f0fdf4', border: '#bbf7d0', text: '#16a34a' },
            error: { bg: '#fef2f2', border: '#fecaca', text: '#dc2626' },
            info: { bg: '#f0f9ff', border: '#bae6fd', text: '#0284c7' },
            warning: { bg: '#fffbeb', border: '#fed7aa', text: '#d97706' }
        };
        
        const color = colors[type] || colors.info;
        
        notification.innerHTML = `
            <div style="
                position: fixed;
                top: 20px;
                right: 20px;
                background: ${color.bg};
                color: ${color.text};
                border: 1px solid ${color.border};
                padding: 16px 20px;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
                z-index: 1000;
                max-width: 400px;
                display: flex;
                align-items: center;
                gap: 12px;
                font-family: 'Inter', sans-serif;
                font-size: 14px;
                line-height: 1.4;
            ">
                <i class="${icons[type]}" style="font-size: 16px; flex-shrink: 0;"></i>
                <span>${message}</span>
                <button onclick="this.parentElement.parentElement.remove()" style="
                    background: none;
                    border: none;
                    color: ${color.text};
                    font-size: 16px;
                    cursor: pointer;
                    padding: 0;
                    margin-left: auto;
                    opacity: 0.7;
                    flex-shrink: 0;
                ">×</button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification && notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }

    initializeUserInterface() {
        // Add smooth transitions to interactive elements
        const interactiveElements = document.querySelectorAll('.action-card, .feature-btn, .dropdown-item');
        
        interactiveElements.forEach(element => {
            element.style.transition = 'transform 0.2s ease, box-shadow 0.2s ease';
            
            element.addEventListener('mouseenter', () => {
                if (!element.disabled) {
                    element.style.transform = 'translateY(-2px)';
                    element.style.boxShadow = '0 8px 25px rgba(0, 0, 0, 0.15)';
                }
            });
            
            element.addEventListener('mouseleave', () => {
                element.style.transform = 'translateY(0)';
                element.style.boxShadow = '';
            });
        });

        // Initialize dashboard animations
        this.triggerEntryAnimations();
    }

    triggerEntryAnimations() {
        const animatedElements = document.querySelectorAll('.welcome-section, .quick-actions, .features-section');
        
        animatedElements.forEach((element, index) => {
            element.style.opacity = '0';
            element.style.transform = 'translateY(30px)';
            
            setTimeout(() => {
                element.style.transition = 'opacity 0.8s ease, transform 0.8s ease';
                element.style.opacity = '1';
                element.style.transform = 'translateY(0)';
            }, index * 200);
        });
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new DashboardManager();
});

// Export for potential module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { DashboardManager };
}