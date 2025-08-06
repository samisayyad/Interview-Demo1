
// Practice Test Manager
class PracticeTestManager {
    constructor(domain) {
        this.domain = domain;
        this.questions = [];
        this.currentQuestion = 0;
        this.answers = [];
        this.timeLeft = 15 * 60; // 15 minutes in seconds
        this.timer = null;
        this.init();
    }

    async init() {
        try {
            await this.loadQuestions();
            this.setupTimer();
            this.renderTest();
            this.startTimer();
        } catch (error) {
            console.error('Error initializing practice test:', error);
            this.showError('Failed to load practice questions. Please try again.');
        }
    }

    async loadQuestions() {
        const response = await fetch(`/api/practice/${this.domain}/questions`);
        const data = await response.json();

        if (!data.success) {
            throw new Error(data.message || 'Failed to load questions');
        }

        this.questions = data.questions;
        this.answers = new Array(this.questions.length).fill(null);
    }

    setupTimer() {
        this.timer = setInterval(() => {
            this.timeLeft--;
            this.updateTimerDisplay();

            if (this.timeLeft <= 0) {
                this.autoSubmit();
            }
        }, 1000);
    }

    updateTimerDisplay() {
        const minutes = Math.floor(this.timeLeft / 60);
        const seconds = this.timeLeft % 60;
        const timeDisplay = document.getElementById('timeDisplay');
        
        timeDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        // Change color when time is running out
        if (this.timeLeft <= 300) { // Last 5 minutes
            timeDisplay.style.color = 'var(--error-color)';
        }
    }

    renderTest() {
        const loadingState = document.getElementById('loadingState');
        const testContainer = document.getElementById('testContainer');

        loadingState.style.display = 'none';
        testContainer.style.display = 'block';

        // Set domain title
        document.getElementById('domainTitle').textContent = this.getDomainDisplayName();

        this.renderCurrentQuestion();
        this.updateProgress();
        this.setupEventListeners();
    }

    getDomainDisplayName() {
        const domainNames = {
            'software-engineering': 'Software Engineering',
            'data-structures': 'Data Structures',
            'algorithms': 'Algorithms',
            'databases': 'Databases',
            'networks': 'Computer Networks',
            'operating-systems': 'Operating Systems'
        };
        return domainNames[this.domain] || 'Practice Test';
    }

    renderCurrentQuestion() {
        const question = this.questions[this.currentQuestion];
        
        document.getElementById('questionNumber').textContent = `Question ${this.currentQuestion + 1}`;
        document.getElementById('questionText').textContent = question.question;

        const optionsContainer = document.getElementById('optionsContainer');
        optionsContainer.innerHTML = question.options.map((option, index) => `
            <div class="option-item ${this.answers[this.currentQuestion] === index ? 'selected' : ''}" 
                 data-option="${index}">
                <div class="option-radio"></div>
                <div class="option-text">${option}</div>
            </div>
        `).join('');

        // Update navigation buttons
        document.getElementById('prevBtn').disabled = this.currentQuestion === 0;
        
        const nextBtn = document.getElementById('nextBtn');
        const submitBtn = document.getElementById('submitBtn');
        
        if (this.currentQuestion === this.questions.length - 1) {
            nextBtn.style.display = 'none';
            submitBtn.style.display = 'inline-flex';
            submitBtn.disabled = !this.isTestComplete();
        } else {
            nextBtn.style.display = 'inline-flex';
            submitBtn.style.display = 'none';
            nextBtn.disabled = this.answers[this.currentQuestion] === null;
        }

        // Update question counter
        document.getElementById('questionCounter').textContent = 
            `Question ${this.currentQuestion + 1} of ${this.questions.length}`;
    }

    updateProgress() {
        const progress = ((this.currentQuestion + 1) / this.questions.length) * 100;
        document.getElementById('progressFill').style.width = `${progress}%`;
    }

    setupEventListeners() {
        // Option selection
        document.getElementById('optionsContainer').addEventListener('click', (e) => {
            const optionItem = e.target.closest('.option-item');
            if (optionItem) {
                this.selectOption(parseInt(optionItem.dataset.option));
            }
        });

        // Navigation buttons
        document.getElementById('prevBtn').addEventListener('click', () => {
            if (this.currentQuestion > 0) {
                this.currentQuestion--;
                this.renderCurrentQuestion();
                this.updateProgress();
            }
        });

        document.getElementById('nextBtn').addEventListener('click', () => {
            if (this.currentQuestion < this.questions.length - 1) {
                this.currentQuestion++;
                this.renderCurrentQuestion();
                this.updateProgress();
            }
        });

        document.getElementById('submitBtn').addEventListener('click', () => {
            this.confirmSubmit();
        });

        // Retake button in results
        document.getElementById('retakeBtn')?.addEventListener('click', () => {
            window.location.reload();
        });
    }

    selectOption(optionIndex) {
        this.answers[this.currentQuestion] = optionIndex;
        
        // Update UI
        const options = document.querySelectorAll('.option-item');
        options.forEach((option, index) => {
            option.classList.toggle('selected', index === optionIndex);
        });

        // Enable navigation buttons
        const nextBtn = document.getElementById('nextBtn');
        const submitBtn = document.getElementById('submitBtn');
        
        if (this.currentQuestion === this.questions.length - 1) {
            submitBtn.disabled = !this.isTestComplete();
        } else {
            nextBtn.disabled = false;
        }
    }

    isTestComplete() {
        return this.answers.every(answer => answer !== null);
    }

    confirmSubmit() {
        const unanswered = this.answers.filter(answer => answer === null).length;
        
        if (unanswered > 0) {
            const confirmed = confirm(
                `You have ${unanswered} unanswered question(s). Are you sure you want to submit?`
            );
            if (!confirmed) return;
        }

        this.submitTest();
    }

    autoSubmit() {
        clearInterval(this.timer);
        alert('Time\'s up! Your test will be submitted automatically.');
        this.submitTest();
    }

    async submitTest() {
        try {
            clearInterval(this.timer);
            
            const response = await fetch('/api/practice/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    domain: this.domain,
                    answers: this.answers
                })
            });

            const data = await response.json();

            if (data.success) {
                this.showResults(data.result);
            } else {
                throw new Error(data.message || 'Failed to submit test');
            }
        } catch (error) {
            console.error('Error submitting test:', error);
            alert('Failed to submit test. Please try again.');
        }
    }

    showResults(result) {
        document.getElementById('testContainer').style.display = 'none';
        document.getElementById('resultsContainer').style.display = 'block';

        // Update results display
        const resultsIcon = document.getElementById('resultsIcon');
        const resultsTitle = document.getElementById('resultsTitle');
        const scorePercentage = document.getElementById('scorePercentage');
        const correctAnswers = document.getElementById('correctAnswers');
        const totalQuestions = document.getElementById('totalQuestions');
        const scoreCircle = document.getElementById('scoreCircle');

        if (result.passed) {
            resultsIcon.classList.remove('failed');
            resultsTitle.textContent = 'Congratulations!';
        } else {
            resultsIcon.classList.add('failed');
            resultsTitle.textContent = 'Keep Practicing!';
        }

        scorePercentage.textContent = `${result.percentage}%`;
        correctAnswers.textContent = result.correct;
        totalQuestions.textContent = result.total;

        // Animate score circle
        const angle = (result.percentage / 100) * 360;
        scoreCircle.style.background = `conic-gradient(var(--primary-color) ${angle}deg, var(--border-color) ${angle}deg)`;

        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    showError(message) {
        const loadingState = document.getElementById('loadingState');
        loadingState.innerHTML = `
            <div class="error-state">
                <i class="fas fa-exclamation-triangle" style="font-size: 2rem; color: var(--error-color); margin-bottom: 1rem;"></i>
                <p style="color: var(--error-color);">${message}</p>
                <button class="btn btn-primary" onclick="window.location.href='/practice'">
                    <i class="fas fa-arrow-left"></i>
                    Back to Practice
                </button>
            </div>
        `;
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    if (typeof domain !== 'undefined') {
        window.practiceTestManager = new PracticeTestManager(domain);
        console.log(`Practice test initialized for domain: ${domain}`);
    } else {
        console.error('Domain not defined');
        window.location.href = '/practice';
    }
});

// Prevent accidental page refresh during test
window.addEventListener('beforeunload', function(e) {
    if (window.practiceTestManager && 
        window.practiceTestManager.currentQuestion >= 0 && 
        document.getElementById('testContainer').style.display !== 'none') {
        e.preventDefault();
        e.returnValue = '';
    }
});
