// --- Модалка ---
const btn = document.getElementById('game-btn');
const modal = document.getElementById('game-modal');
const closeBtn = document.getElementById('close-btn');
const restartBtn = document.getElementById('restart-btn');
const board = document.getElementById('game-board');
const movesEl = document.getElementById('moves');

let moves = 0;
let tiles = [];

function initGame() {
    tiles = [...Array(16).keys()].map(i => i === 15 ? null : i + 1);
    for (let i = tiles.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [tiles[i], tiles[j]] = [tiles[j], tiles[i]];
    }
    moves = 0;
    render();
}

function render() {
    board.innerHTML = '';
    tiles.forEach((val, idx) => {
        const div = document.createElement('div');
        div.className = 'tile' + (val === null ? ' empty' : '');
        div.textContent = val === null ? '' : val;
        div.onclick = () => move(idx);
        board.appendChild(div);
    });
    movesEl.textContent = 'Ходы: ' + moves;
}

function move(idx) {
    const emptyIdx = tiles.indexOf(null);
    const r1 = Math.floor(idx / 4), c1 = idx % 4;
    const r2 = Math.floor(emptyIdx / 4), c2 = emptyIdx % 4;
    if (Math.abs(r1 - r2) + Math.abs(c1 - c2) === 1) {
        [tiles[idx], tiles[emptyIdx]] = [tiles[emptyIdx], tiles[idx]];
        moves++;
        render();
        if (isSolved()) setTimeout(() => alert('Победа! Ходов: ' + moves), 200);
    }
}

function isSolved() {
    for (let i = 0; i < 15; i++) if (tiles[i] !== i + 1) return false;
    return tiles[15] === null;
}

btn.onclick = () => { modal.classList.remove('hidden'); initGame(); };
closeBtn.onclick = () => modal.classList.add('hidden');
restartBtn.onclick = initGame;

// --- Фоновые символы ---
const canvas = document.getElementById('bg-canvas');
const ctx = canvas.getContext('2d');
let symbols = [];

const chars = ['†', '✝', '♡', '♥', '☠', '⛧', '⚝', 'ॐ', '卍', '☯', '✦', '✧'];

function resize() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
}
window.addEventListener('resize', resize);
resize();

for (let i = 0; i < 40; i++) {
    symbols.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        size: 14 + Math.random() * 22,
        char: chars[Math.floor(Math.random() * chars.length)],
        vy: 0.3 + Math.random() * 0.7,
        vx: (Math.random() - 0.5) * 0.3,
        alpha: 0.3 + Math.random() * 0.5
    });
}

function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    symbols.forEach(s => {
        s.y += s.vy;
        s.x += s.vx;
        if (s.y > canvas.height + 30) { s.y = -30; s.x = Math.random() * canvas.width; }
        if (s.x < -30) s.x = canvas.width + 30;
        if (s.x > canvas.width + 30) s.x = -30;
        ctx.font = s.size + 'px serif';
        ctx.fillStyle = `rgba(168, 85, 247, ${s.alpha})`;
        ctx.fillText(s.char, s.x, s.y);
    });
    requestAnimationFrame(animate);
}
animate();