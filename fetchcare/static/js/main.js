/* FetchCare AI - Main JavaScript */

document.addEventListener('DOMContentLoaded', function() {

    // === Navbar scroll effect ===
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            navbar.classList.toggle('scrolled', window.scrollY > 50);
        });
    }

    // === Mobile nav toggle ===
    const navToggle = document.querySelector('.nav-toggle');
    const navLinks = document.querySelector('.nav-links');
    if (navToggle && navLinks) {
        navToggle.addEventListener('click', () => {
            navLinks.classList.toggle('active');
        });
    }

    // === Scroll animations ===
    const animateElements = document.querySelectorAll('.animate-on-scroll');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });
    animateElements.forEach(el => observer.observe(el));

    // === Auto-dismiss messages ===
    const messages = document.querySelectorAll('.message');
    messages.forEach(msg => {
        setTimeout(() => {
            msg.style.opacity = '0';
            msg.style.transform = 'translateX(100px)';
            setTimeout(() => msg.remove(), 300);
        }, 4000);
    });

    // === Chatbot ===
    const chatToggle = document.getElementById('chatbot-toggle');
    const chatWindow = document.getElementById('chatbot-window');
    const chatClose = document.getElementById('chatbot-close');
    const chatInput = document.getElementById('chat-input');
    const chatSend = document.getElementById('chat-send');
    const chatMessages = document.getElementById('chat-messages');

    if (chatToggle && chatWindow) {
        chatToggle.addEventListener('click', () => {
            chatWindow.classList.toggle('active');
            if (chatWindow.classList.contains('active') && chatInput) {
                chatInput.focus();
            }
        });
    }
    if (chatClose) {
        chatClose.addEventListener('click', () => {
            chatWindow.classList.remove('active');
        });
    }

    function addChatMessage(content, isBot = false) {
        if (!chatMessages) return;
        const div = document.createElement('div');
        div.className = `chat-message ${isBot ? 'bot' : 'user'}`;
        // Support markdown-like bold
        content = content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        content = content.replace(/\n/g, '<br>');
        div.innerHTML = content;
        chatMessages.appendChild(div);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showTypingIndicator() {
        if (!chatMessages) return;
        const div = document.createElement('div');
        div.className = 'chat-message bot typing-msg';
        div.innerHTML = '<span class="typing-indicator"><span></span><span></span><span></span></span>';
        chatMessages.appendChild(div);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return div;
    }

    async function sendChatMessage() {
        if (!chatInput) return;
        const message = chatInput.value.trim();
        if (!message) return;

        addChatMessage(message, false);
        chatInput.value = '';

        const typingEl = showTypingIndicator();

        try {
            const response = await fetch('/chatbot/message/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCSRFToken(),
                },
                body: JSON.stringify({ message: message })
            });
            const data = await response.json();
            if (typingEl) typingEl.remove();

            if (data.response) {
                addChatMessage(data.response, true);
            }
        } catch (err) {
            if (typingEl) typingEl.remove();
            addChatMessage("Sorry, I'm having trouble connecting. Please try again. 🐾", true);
        }
    }

    if (chatSend) {
        chatSend.addEventListener('click', sendChatMessage);
    }
    if (chatInput) {
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendChatMessage();
        });
    }

    // === CSRF Token ===
    function getCSRFToken() {
        const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
        return cookie ? cookie.split('=')[1] : '';
    }

    // === Paw print trail on click ===
    document.addEventListener('click', (e) => {
        const paw = document.createElement('div');
        paw.className = 'paw-trail';
        paw.textContent = '🐾';
        paw.style.left = (e.clientX - 10) + 'px';
        paw.style.top = (e.clientY - 10) + 'px';
        document.body.appendChild(paw);
        setTimeout(() => paw.remove(), 1000);
    });

    // === File upload preview ===
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            const preview = this.closest('.upload-area')?.querySelector('.preview-img');
            if (preview && this.files[0]) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    preview.src = e.target.result;
                    preview.style.display = 'block';
                };
                reader.readAsDataURL(this.files[0]);
            }
        });
    });

    // === Smooth scroll for anchor links ===
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // === Counter animation for stats ===
    function animateCounters() {
        document.querySelectorAll('.hero-stat-value, .stat-card-value').forEach(el => {
            const target = parseInt(el.textContent);
            if (isNaN(target)) return;
            let current = 0;
            const increment = target / 30;
            const timer = setInterval(() => {
                current += increment;
                if (current >= target) {
                    current = target;
                    clearInterval(timer);
                }
                el.textContent = Math.floor(current).toLocaleString();
            }, 50);
        });
    }

    // Trigger counter animation when visible
    const statElements = document.querySelectorAll('.hero-stats, .stats-grid');
    const statObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateCounters();
                statObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.3 });
    statElements.forEach(el => statObserver.observe(el));
});
