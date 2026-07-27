document.addEventListener('DOMContentLoaded', () => {

    const menuToggle = document.querySelector('.menu-toggle');
    const navLinks = document.querySelector('.nav-links');
    if (menuToggle && navLinks) {
        menuToggle.addEventListener('click', () => {
            navLinks.classList.toggle('open');
        });
    }

    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(flash => {
        setTimeout(() => {
            flash.style.opacity = '0';
            flash.style.transform = 'translateY(-10px)';
            setTimeout(() => flash.remove(), 400);
        }, 4000);
    });

    const statValues = document.querySelectorAll('.stat-value[data-target]');
    if (statValues.length > 0) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateCounter(entry.target);
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });

        statValues.forEach(el => observer.observe(el));
    }

    function animateCounter(el) {
        const target = parseInt(el.dataset.target);
        const duration = 1500;
        const start = performance.now();

        function update(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            const ease = 1 - Math.pow(1 - progress, 3);
            el.textContent = Math.floor(target * ease);
            if (progress < 1) requestAnimationFrame(update);
            else el.textContent = target;
        }
        requestAnimationFrame(update);
    }

    const tabs = document.querySelectorAll('.leaderboard-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            loadLeaderboard(tab.dataset.category);
        });
    });

    window.loadLeaderboard = function(category = 'overall') {
        const list = document.getElementById('leaderboard-list');
        if (!list) return;

        fetch(`/api/leaderboard?category=${category}`)
            .then(r => r.json())
            .then(data => {
                if (data.length === 0) {
                    list.innerHTML = `
                        <div class="empty-state">
                            <div class="icon">🏆</div>
                            <h3>No rankings yet</h3>
                            <p>Complete synapse sessions to climb the leaderboard!</p>
                        </div>`;
                    return;
                }

                list.innerHTML = data.map(user => `
                    <a href="/profile/${user.id}" class="leaderboard-item" style="animation-delay: ${user.rank * 0.05}s">
                        <div class="leaderboard-rank">${getRankIcon(user.rank)}</div>
                        <div class="avatar avatar-sm" style="background: ${user.color}">${user.initials}</div>
                        <div class="leaderboard-user">
                            <div class="name">${user.name}</div>
                            <div class="college">${user.college}</div>
                        </div>
                        <div class="leaderboard-points">
                            ${user.points} <small>SP</small>
                        </div>
                    </a>
                `).join('');
            })
            .catch(err => {
                console.error('Leaderboard error:', err);
                list.innerHTML = '<div class="empty-state"><p>Failed to load leaderboard</p></div>';
            });
    };

    function getRankIcon(rank) {
        if (rank === 1) return '👑';
        if (rank === 2) return '🥈';
        if (rank === 3) return '🥉';
        return `#${rank}`;
    }

    if (document.getElementById('leaderboard-list')) {
        loadLeaderboard('overall');
    }

    document.querySelectorAll('.star-rating label').forEach(label => {
        label.addEventListener('click', () => {
            label.style.transform = 'scale(1.3)';
            setTimeout(() => { label.style.transform = ''; }, 200);
        });
    });

    window.openRequestModal = function(userId, userName, skillDomain) {
        const modal = document.getElementById('request-modal');
        if (!modal) return;

        document.getElementById('modal-user-name').textContent = userName;
        document.getElementById('modal-skill-domain').textContent = skillDomain;
        document.getElementById('request-receiver-id').value = userId;
        document.getElementById('request-skill-domain').value = skillDomain;

        modal.classList.add('active');
    };

    window.closeRequestModal = function() {
        const modal = document.getElementById('request-modal');
        if (modal) modal.classList.remove('active');
    };

    const modalOverlay = document.getElementById('request-modal');
    if (modalOverlay) {
        modalOverlay.addEventListener('click', (e) => {
            if (e.target === modalOverlay) closeRequestModal();
        });
    }

    document.addEventListener('nodeselect', (e) => {
        const sidebar = document.getElementById('graph-sidebar');
        if (!sidebar) return;

        const node = e.detail;
        if (!node) {
            sidebar.innerHTML = `
                <h4>Knowledge Network</h4>
                <p class="text-secondary" style="font-size: 0.9rem; margin-top: 8px;">
                    Click a node to see details.<br>
                    Drag to move nodes.<br>
                    Scroll to zoom.
                </p>`;
            return;
        }

        sidebar.innerHTML = `
            <div style="text-align: center; margin-bottom: 16px;">
                <div class="avatar avatar-lg" style="background: ${node.color}; margin: 0 auto 12px;">
                    ${node.initials}
                </div>
                <h4>${node.name}</h4>
                <p class="text-muted" style="font-size: 0.85rem;">${node.college}</p>
            </div>
            <div style="display: flex; justify-content: space-around; margin-bottom: 16px;">
                <div class="profile-stat">
                    <div class="value">${node.points}</div>
                    <div class="label">Points</div>
                </div>
            </div>
            <div style="margin-bottom: 12px;">
                <span class="badge badge-blue">${node.strongest_skill}</span>
            </div>
            <a href="/profile/${node.id}" class="btn btn-primary btn-sm btn-block">View Profile</a>
        `;
    });

    const animElements = document.querySelectorAll('.animate-on-scroll');
    if (animElements.length > 0) {
        const scrollObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate-in');
                    scrollObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });

        animElements.forEach(el => scrollObserver.observe(el));
    }

});
