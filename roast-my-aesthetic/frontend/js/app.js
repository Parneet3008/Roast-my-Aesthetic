/**
 * Roast My Aesthetic — Main App Logic
 * Handles image upload, text input, intensity control, and roast API calls.
 */

const API_BASE = '';
const INTENSITIES = ['gentle', 'standard', 'brutal', 'unhinged'];
const INTENSITY_LABELS = ['GENTLE NUDGE', 'STANDARD ROAST', 'BRUTAL TAKEDOWN', 'UNHINGED MODE'];

// State
let uploadedImages = []; // base64 strings
let currentIntensity = 'standard';
let lastRoastId = null;

// DOM Elements
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const previewGrid = document.getElementById('previewGrid');
const textInput = document.getElementById('textInput');
const intensitySlider = document.getElementById('intensitySlider');
const intensityLabel = document.getElementById('intensityLabel');
const emojiTrack = document.getElementById('emojiTrack');
const roastBtn = document.getElementById('roastBtn');
const resultsSection = document.getElementById('resultsSection');
const authNavBtn = document.getElementById('authNavBtn');

// Check auth state
function checkAuth() {
    const token = localStorage.getItem('roast_token');
    const user = JSON.parse(localStorage.getItem('roast_user') || 'null');
    if (token && user) {
        authNavBtn.textContent = user.username || 'Profile';
        authNavBtn.href = '#';
        authNavBtn.onclick = (e) => {
            e.preventDefault();
            if (confirm('Log out?')) {
                localStorage.removeItem('roast_token');
                localStorage.removeItem('roast_user');
                location.reload();
            }
        };
    }
}
checkAuth();

// === Upload Zone ===
uploadZone.addEventListener('click', (e) => {
    if (e.target.closest('.preview-remove')) return;
    fileInput.click();
});

uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('drag-over');
});

uploadZone.addEventListener('dragleave', () => {
    uploadZone.classList.remove('drag-over');
});

uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('drag-over');
    handleFiles(e.dataTransfer.files);
});

fileInput.addEventListener('change', (e) => {
    handleFiles(e.target.files);
});

// Handle paste
document.addEventListener('paste', (e) => {
    const items = e.clipboardData?.items;
    if (!items) return;
    const files = [];
    for (const item of items) {
        if (item.type.startsWith('image/')) {
            files.push(item.getAsFile());
        }
    }
    if (files.length) handleFiles(files);
});

function handleFiles(files) {
    const remaining = 6 - uploadedImages.length;
    const toProcess = Array.from(files).slice(0, remaining);

    toProcess.forEach(file => {
        if (!file.type.startsWith('image/')) return;
        const reader = new FileReader();
        reader.onload = (e) => {
            uploadedImages.push(e.target.result);
            renderPreviews();
        };
        reader.readAsDataURL(file);
    });
}

function renderPreviews() {
    previewGrid.innerHTML = '';
    uploadedImages.forEach((img, i) => {
        const div = document.createElement('div');
        div.className = 'preview-item';
        div.innerHTML = `
            <img src="${img}" alt="Upload ${i + 1}">
            <button class="preview-remove" onclick="removeImage(${i})">✕</button>
        `;
        previewGrid.appendChild(div);
    });
}

window.removeImage = function(index) {
    uploadedImages.splice(index, 1);
    renderPreviews();
};

// === Intensity Slider ===
intensitySlider.addEventListener('input', (e) => {
    const val = parseInt(e.target.value);
    currentIntensity = INTENSITIES[val];
    intensityLabel.textContent = INTENSITY_LABELS[val];

    // Update emoji active state
    const emojis = emojiTrack.querySelectorAll('span');
    emojis.forEach((em, i) => {
        em.classList.toggle('active', i === val);
    });
});

// Emoji click
emojiTrack.querySelectorAll('span').forEach((em, i) => {
    em.addEventListener('click', () => {
        if (i > 3) return; // last emoji is decorative
        intensitySlider.value = i;
        intensitySlider.dispatchEvent(new Event('input'));
    });
});

// === Roast Button ===
roastBtn.addEventListener('click', async () => {
    const text = textInput.value.trim();
    if (!uploadedImages.length && !text) {
        showToast('Drop an image or describe your aesthetic first! 📸');
        return;
    }

    // Show loading
    roastBtn.classList.add('loading');

    try {
        const res = await fetch(`${API_BASE}/api/roast`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                images: uploadedImages,
                text_description: text,
                intensity: currentIntensity
            })
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || 'Roast failed');
        }

        const data = await res.json();
        displayResults(data);
    } catch (err) {
        showToast('❌ ' + err.message);
    } finally {
        roastBtn.classList.remove('loading');
    }
});

// === Display Results ===
function displayResults(data) {
    lastRoastId = data.id;
    document.getElementById('diagnosisBadge').textContent = data.diagnosis;
    document.getElementById('roastText').textContent = data.roast;
    document.getElementById('complimentText').textContent = data.compliment;
    document.getElementById('upgradeText').textContent = data.vibe_upgrade;
    document.getElementById('memeText').textContent = data.meme_caption;

    // Animate score
    const scoreRing = document.getElementById('scoreRing');
    const scoreValue = document.getElementById('scoreValue');
    scoreRing.style.setProperty('--score', '0');
    scoreValue.textContent = '0';

    resultsSection.classList.add('visible');
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

    // Animate score counter
    let current = 0;
    const target = data.score;
    const interval = setInterval(() => {
        current += 1;
        if (current > target) { clearInterval(interval); return; }
        scoreRing.style.setProperty('--score', current);
        scoreValue.textContent = current;
    }, 20);
}

// === Share / Copy ===
document.getElementById('shareBtn')?.addEventListener('click', () => {
    const diagnosis = document.getElementById('diagnosisBadge').textContent;
    const roast = document.getElementById('roastText').textContent;
    const compliment = document.getElementById('complimentText').textContent;
    const text = `🔥 ROAST MY AESTHETIC RESULTS\n\n📋 Diagnosis: ${diagnosis}\n\n🔥 Roast: ${roast}\n\n💖 Compliment: ${compliment}\n\nGet roasted at: ${window.location.origin}`;

    navigator.clipboard.writeText(text).then(() => showToast('📋 Copied to clipboard!'));
});

// === Roast Again ===
document.getElementById('roastAgainBtn')?.addEventListener('click', () => {
    resultsSection.classList.remove('visible');
    uploadedImages = [];
    renderPreviews();
    textInput.value = '';
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

// === Toast ===
function showToast(message) {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.classList.add('visible');
    setTimeout(() => toast.classList.remove('visible'), 3000);
}
