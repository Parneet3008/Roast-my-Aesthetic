/**
 * Hall of Fame Logic — Load and display community roasts
 */

const hallList = document.getElementById('hallList');
const hallEmpty = document.getElementById('hallEmpty');

async function loadHallOfFame() {
    try {
        const res = await fetch('/api/hall-of-fame?limit=20');
        const data = await res.json();

        if (!data.roasts || data.roasts.length === 0) {
            hallEmpty.style.display = 'block';
            return;
        }

        hallEmpty.style.display = 'none';
        hallList.innerHTML = '';

        data.roasts.forEach(roast => {
            const card = document.createElement('div');
            card.className = 'hall-roast-card';
            card.innerHTML = `
                <div class="hall-roast-meta">
                    <span class="hall-roast-user">@${roast.username || 'anonymous'}</span>
                    <span class="hall-roast-diagnosis">${roast.diagnosis_label}</span>
                </div>
                <p class="hall-roast-text">${roast.roast_text}</p>
                <div class="hall-roast-footer">
                    <button class="vote-btn" onclick="voteRoast(${roast.id})">
                        🔥 <span>${roast.vote_count}</span>
                    </button>
                    <span style="color:#888;font-size:0.8rem;">score: ${roast.aesthetic_score}/100</span>
                </div>
            `;
            hallList.appendChild(card);
        });
    } catch (err) {
        console.error('Failed to load hall of fame:', err);
    }
}

window.voteRoast = async function(roastId) {
    const token = localStorage.getItem('roast_token');
    if (!token) {
        showToast('Log in to vote! 🔐');
        return;
    }

    try {
        const res = await fetch(`/api/hall-of-fame/${roastId}/vote`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ vote_type: 'up' })
        });
        if (res.ok) {
            loadHallOfFame(); // Refresh
            showToast('🔥 Vote recorded!');
        }
    } catch (err) {
        showToast('Vote failed');
    }
};

function showToast(message) {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.classList.add('visible');
    setTimeout(() => toast.classList.remove('visible'), 3000);
}

// Check auth state for nav
const authNavBtn = document.getElementById('authNavBtn');
const token = localStorage.getItem('roast_token');
const user = JSON.parse(localStorage.getItem('roast_user') || 'null');
if (token && user) {
    authNavBtn.textContent = user.username || 'Profile';
}

loadHallOfFame();
