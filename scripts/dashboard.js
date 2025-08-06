// Dashboard JavaScript Module
class DashboardManager {
    constructor() {
        this.userData = this.getUserData();
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadUserData();
        this.triggerAnimations();
        this.checkAuthentication();
    }

    setupEventListeners() {
        // User menu toggle
        const userMenuBtn = document.getElementById('userMenuBtn');
        const userDropdown = document.getElementById('userDropdown');

        if (userMenuBtn && userDropdown) {
            userMenuBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                userDropdown.classList.toggle('active');
            });

            // Close dropdown when clicking outside
            document.addEventListener('click', () => {
                userDropdown.classList.remove('active');
            });

            userDropdown.addEventListener('click', (e) => {
                e.stopPropagation();
            });
        }

        // Logout functionality
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => this.logout());
        }

        // Quick action buttons
        const startInterviewBtn = document.getElementById('startInterviewBtn');
        const chatbotBtn = document.getElementById('chatbotBtn');
        const getStartedBtn = document.getElementById('getStartedBtn');

        if (startInterviewBtn) {
            startInterviewBtn.addEventListener('click', () => this.startInterview());
        }

        if (chatbotBtn) {
            chatbotBtn.addEventListener('click', () => this.openChatbot());
        }

        if (getStartedBtn) {
            getStartedBtn.addEventListener('click', () => this.startInterview());
        }
    }

    checkAuthentication() {
        // Check if user is authenticated
        const authStatus = sessionStorage.getItem('authStatus');
        if (authStatus !== 'authenticated') {
            // Redirect to login if not authenticated
            window.location.href = 'login.html';
            return;
        }
    }

    getUserData() {
        try {
            const userData = sessionStorage.getItem('userData');
            return userData ? JSON.parse(userData) : null;
        } catch (error) {
            console.warn('Failed to parse user data:', error);
            return null;
        }
    }

    loadUserData() {
        const userNameSpan = document.getElementById('userName');

        if (this.userData && userNameSpan) {
            const firstName = this.userData.firstName || this.userData.email || 'User';
            userNameSpan.textContent = `Welcome, ${firstName}!`;
        }
    }

    startInterview() {
        // For now, show a coming soon message
        this.showNotification('Interview Practice coming soon! We\'re working hard to bring you this feature.', 'info');
    }

    openChatbot() {
        // For now, show a coming soon message
        this.showNotification('AI Chatbot coming soon! Get ready for personalized interview tips and guidance.', 'info');
    }

    async logout() {
        try {
            const response = await fetch('/api/logout', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            if (response.ok) {
                // Clear local storage
                sessionStorage.removeItem('authStatus');
                sessionStorage.removeItem('userData');
                localStorage.removeItem('userPreferences');

                // Redirect to login
                window.location.href = '/login';
            } else {
                throw new Error('Logout failed');
            }
        } catch (error) {
            console.error('Logout error:', error);
            // Force redirect even if logout fails
            window.location.href = '/login';
        }
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;

        // Set up notification content
        const icon = this.getNotificationIcon(type);
        notification.innerHTML = `
            <div class="notification-content">
                <i class="${icon}"></i>
                <span>${message}</span>
            </div>
            <button class="notification-close">
                <i class="fas fa-times"></i>
            </button>
        `;

        // Add styles
        Object.assign(notification.style, {
            position: 'fixed',
            top: '20px',
            right: '20px',
            maxWidth: '400px',
            padding: '16px 20px',
            borderRadius: '8px',
            boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)',
            backgroundColor: this.getNotificationColor(type),
            color: type === 'info' ? '#1e40af' : type === 'success' ? '#166534' : '#dc2626',
            border: `1px solid ${this.getNotificationBorderColor(type)}`,
            zIndex: '1000',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '12px',
            transform: 'translateX(100%)',
            transition: 'transform 0.3s ease'
        });

        // Style notification content
        const content = notification.querySelector('.notification-content');
        Object.assign(content.style, {
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            fontSize: '14px',
            fontWeight: '500'
        });

        // Style close button
        const closeBtn = notification.querySelector('.notification-close');
        Object.assign(closeBtn.style, {
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            color: 'inherit',
            fontSize: '12px',
            padding: '4px',
            borderRadius: '4px',
            transition: 'background-color 0.2s ease'
        });

        closeBtn.addEventListener('click', () => this.hideNotification(notification));
        closeBtn.addEventListener('mouseenter', () => {
            closeBtn.style.backgroundColor = 'rgba(0, 0, 0, 0.1)';
        });
        closeBtn.addEventListener('mouseleave', () => {
            closeBtn.style.backgroundColor = 'transparent';
        });

        // Add to page
        document.body.appendChild(notification);

        // Animate in
        requestAnimationFrame(() => {
            notification.style.transform = 'translateX(0)';
        });

        // Auto-hide after 5 seconds
        setTimeout(() => {
            this.hideNotification(notification);
        }, 5000);
    }

    getNotificationIcon(type) {
        const icons = {
            info: 'fas fa-info-circle',
            success: 'fas fa-check-circle',
            warning: 'fas fa-exclamation-triangle',
            error: 'fas fa-exclamation-circle'
        };
        return icons[type] || icons.info;
    }

    getNotificationColor(type) {
        const colors = {
            info: '#dbeafe',
            success: '#d1fae5',
            warning: '#fef3c7',
            error: '#fee2e2'
        };
        return colors[type] || colors.info;
    }

    getNotificationBorderColor(type) {
        const colors = {
            info: '#93c5fd',
            success: '#86efac',
            warning: '#fcd34d',
            error: '#fca5a5'
        };
        return colors[type] || colors.info;
    }

    hideNotification(notification) {
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }

    triggerAnimations() {
        // Add entrance animations to sections
        const sections = document.querySelectorAll('.welcome-section, .quick-actions, .features-section, .activity-section');

        sections.forEach((section, index) => {
            section.classList.add('fade-in-up');
            section.style.animationDelay = `${index * 0.1}s`;
        });
    }

    // Utility method to format dates
    formatDate(date) {
        return new Intl.DateTimeFormat('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        }).format(new Date(date));
    }

    // Utility method to calculate time ago
    timeAgo(date) {
        const now = new Date();
        const diffInMs = now - new Date(date);
        const diffInHours = Math.floor(diffInMs / (1000 * 60 * 60));
        const diffInDays = Math.floor(diffInHours / 24);

        if (diffInHours < 1) {
            return 'Just now';
        } else if (diffInHours < 24) {
            return `${diffInHours} hour${diffInHours > 1 ? 's' : ''} ago`;
        } else if (diffInDays < 7) {
            return `${diffInDays} day${diffInDays > 1 ? 's' : ''} ago`;
        } else {
            return this.formatDate(date);
        }
    }
}

// Global function to initialize dashboard
function initializeDashboard() {
    new DashboardManager();
}

// Export for potential module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { DashboardManager, initializeDashboard };
}