// Theme Management
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    applyTheme(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    applyTheme(newTheme);
    saveTheme(newTheme);
}

function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    updateThemeIcon(theme);
}

function saveTheme(theme) {
    localStorage.setItem('theme', theme);
}

function updateThemeIcon(theme) {
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
        themeToggle.setAttribute('title', theme === 'dark' ? 'Chuyển sang chế độ sáng' : 'Chuyển sang chế độ tối');
    }
}

// Markdown real-time preview with KaTeX support
function initMarkdownPreview() {
    const editor = document.getElementById('markdown-input');
    const preview = document.getElementById('markdown-preview');
    
    if (editor && preview) {
        editor.addEventListener('input', function() {
            const markdown = editor.value;
            // Parse markdown
            let html = marked.parse(markdown);
            preview.innerHTML = html;
            
            // Render LaTeX formulas with KaTeX
            if (typeof renderMathInElement !== 'undefined') {
                renderMathInElement(preview, {
                    delimiters: [
                        {left: '$$', right: '$$', display: true},
                        {left: '$', right: '$', display: false},
                        {left: '\\[', right: '\\]', display: true},
                        {left: '\\(', right: '\\)', display: false}
                    ],
                    throwOnError: false
                });
            }
        });
    }
}

// Tab functionality
function initTabs() {
    const tabs = document.querySelectorAll('.tab');
    const contents = document.querySelectorAll('.tab-content');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            const target = this.getAttribute('data-tab');
            
            // Remove active class from all tabs and contents
            tabs.forEach(t => t.classList.remove('active'));
            contents.forEach(c => c.classList.remove('active'));
            
            // Add active class to clicked tab and corresponding content
            this.classList.add('active');
            document.getElementById(target).classList.add('active');
        });
    });
}

// Upvote functionality
function upvoteComment(commentId) {
    fetch(`/comment/${commentId}/upvote/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            document.querySelector(`#comment-${commentId} .upvote-count`).textContent = data.upvotes;
            document.querySelector(`#comment-${commentId} .upvote-btn`).classList.toggle('active');
        }
    });
}

function upvotePost(postId) {
    fetch(`/forum/${postId}/upvote/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            document.querySelector(`#post-${postId} .upvote-count`).textContent = data.upvotes;
            document.querySelector(`#post-${postId} .upvote-btn`).classList.toggle('active');
        }
    });
}

// Submit solution
function submitSolution(problemId, contestId = null) {
    const answerType = document.querySelector('input[name="answer_type"]:checked')?.value || 
                       (document.getElementById('markdown-tab').classList.contains('active') ? 'markdown' : 'image');
    const formData = new FormData();
    
    formData.append('answer_type', answerType);
    
    // If contest submission, add contest_id
    if (contestId) {
        formData.append('contest_id', contestId);
    }
    
    if (answerType === 'markdown') {
        const content = document.getElementById('markdown-input').value;
        if (!content.trim()) {
            alert('Vui lòng nhập lời giải');
            return;
        }
        formData.append('content', content);
    } else {
        const image = document.getElementById('image-input').files[0];
        if (!image) {
            alert('Vui lòng chọn hình ảnh');
            return;
        }
        formData.append('image', image);
    }
    
    const submitBtn = document.getElementById('submit-btn');
    const resultDiv = document.getElementById('submission-result');
    
    // Hide previous result
    if (resultDiv) {
        resultDiv.classList.add('hidden');
    }
    
    // Show loading state
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="loading"></span> Đang chấm bài...';
    
    fetch(`/practice/${problemId}/submit/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
        },
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Simulate processing time (random 3-5 seconds)
            setTimeout(() => {
                // Update result
                document.getElementById('result-score').textContent = data.score;
                document.getElementById('result-feedback').textContent = data.feedback;
                
                // Show result with animation
                if (resultDiv) {
                    resultDiv.classList.remove('hidden');
                    resultDiv.classList.add('fade-in');
                    
                    // Add score color based on value
                    const scoreElement = document.getElementById('result-score');
                    if (data.score >= 80) {
                        scoreElement.style.color = 'var(--color-easy)';
                    } else if (data.score >= 60) {
                        scoreElement.style.color = 'var(--color-medium)';
                    } else {
                        scoreElement.style.color = 'var(--color-hard)';
                    }
                }
                
                // Reset button
                submitBtn.disabled = false;
                submitBtn.textContent = 'Nộp bài';
                
                // If contest submission, reload after showing result
                if (contestId) {
                    setTimeout(() => {
                        location.reload();
                    }, 2000);
                }
            }, Math.random() * 2000 + 3000); // Random 3-5 second delay
        } else {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Nộp bài';
            alert('Có lỗi xảy ra. Vui lòng thử lại.');
        }
    })
    .catch(error => {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Nộp bài';
        alert('Có lỗi xảy ra. Vui lòng thử lại.');
    });
}

// Add comment
function addComment(problemId) {
    const content = document.getElementById('comment-input').value;
    if (!content.trim()) return;
    
    fetch(`/practice/${problemId}/comment/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `content=${encodeURIComponent(content)}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            location.reload();
        }
    });
}

// Toggle solution visibility
function toggleSolution() {
    const solution = document.getElementById('solution-content');
    const btn = document.getElementById('toggle-solution-btn');
    
    if (solution.classList.contains('hidden')) {
        solution.classList.remove('hidden');
        solution.classList.add('fade-in');
        btn.textContent = 'Ẩn lời giải';
    } else {
        solution.classList.add('hidden');
        btn.textContent = 'Xem lời giải';
    }
}

// Contest countdown timer
function updateCountdown(endTime, elementId) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    function update() {
        const now = new Date().getTime();
        const distance = new Date(endTime).getTime() - now;
        
        if (distance < 0) {
            element.textContent = 'Đã kết thúc';
            return;
        }
        
        const days = Math.floor(distance / (1000 * 60 * 60 * 24));
        const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((distance % (1000 * 60)) / 1000);
        
        let text = '';
        if (days > 0) text += `${days}d `;
        text += `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        element.textContent = text;
    }
    
    update();
    setInterval(update, 1000);
}

// Get CSRF token from cookie
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initTheme();
    initMarkdownPreview();
    initTabs();
});
