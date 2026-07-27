/**
 * SynapseMap — Skill Radar Chart
 * Renders an 8-axis radar/spider chart on Canvas showing skills vs learning goals.
 */

class RadarChart {
    constructor(canvasId, options = {}) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;

        this.ctx = this.canvas.getContext('2d');
        this.size = options.size || 280;
        this.canvas.width = this.size * 2;
        this.canvas.height = this.size * 2;
        this.canvas.style.width = this.size + 'px';
        this.canvas.style.height = this.size + 'px';
        this.cx = this.size;
        this.cy = this.size;
        this.radius = this.size * 0.75;
        this.levels = 5;
        this.labels = [];
        this.skillData = [];
        this.learnData = [];
        this.animProgress = 0;
        this.animating = false;

        this.colors = {
            grid: 'rgba(255, 255, 255, 0.06)',
            gridLine: 'rgba(255, 255, 255, 0.08)',
            label: '#9898a8',
            skill: 'rgba(67, 97, 238, 0.35)',
            skillBorder: '#4361ee',
            learn: 'rgba(6, 214, 160, 0.2)',
            learnBorder: '#06d6a0',
            dot: '#ffffff'
        };
    }

    setData(labels, skills, learning) {
        this.labels = labels;
        this.skillData = skills;
        this.learnData = learning;
        this.animate();
    }

    animate() {
        this.animProgress = 0;
        this.animating = true;
        const step = () => {
            this.animProgress = Math.min(1, this.animProgress + 0.04);
            this.draw();
            if (this.animProgress < 1) {
                requestAnimationFrame(step);
            } else {
                this.animating = false;
            }
        };
        requestAnimationFrame(step);
    }

    getPoint(index, value, maxValue) {
        const angle = (Math.PI * 2 * index / this.labels.length) - Math.PI / 2;
        const r = (value / maxValue) * this.radius * this.animProgress;
        return {
            x: this.cx + r * Math.cos(angle),
            y: this.cy + r * Math.sin(angle)
        };
    }

    draw() {
        const ctx = this.ctx;
        const n = this.labels.length;
        if (n === 0) return;

        ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        // Draw grid levels
        for (let lvl = 1; lvl <= this.levels; lvl++) {
            ctx.beginPath();
            const r = (lvl / this.levels) * this.radius;
            for (let i = 0; i <= n; i++) {
                const angle = (Math.PI * 2 * (i % n) / n) - Math.PI / 2;
                const x = this.cx + r * Math.cos(angle);
                const y = this.cy + r * Math.sin(angle);
                if (i === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.closePath();
            ctx.strokeStyle = this.colors.gridLine;
            ctx.lineWidth = 1;
            ctx.stroke();
        }

        // Draw axis lines
        for (let i = 0; i < n; i++) {
            const angle = (Math.PI * 2 * i / n) - Math.PI / 2;
            ctx.beginPath();
            ctx.moveTo(this.cx, this.cy);
            ctx.lineTo(
                this.cx + this.radius * Math.cos(angle),
                this.cy + this.radius * Math.sin(angle)
            );
            ctx.strokeStyle = this.colors.grid;
            ctx.lineWidth = 1;
            ctx.stroke();
        }

        // Draw learning goals area (behind skills)
        if (this.learnData.length > 0) {
            ctx.beginPath();
            for (let i = 0; i <= n; i++) {
                const pt = this.getPoint(i % n, this.learnData[i % n] || 0, this.levels);
                if (i === 0) ctx.moveTo(pt.x, pt.y);
                else ctx.lineTo(pt.x, pt.y);
            }
            ctx.closePath();
            ctx.fillStyle = this.colors.learn;
            ctx.fill();
            ctx.strokeStyle = this.colors.learnBorder;
            ctx.lineWidth = 2;
            ctx.setLineDash([6, 4]);
            ctx.stroke();
            ctx.setLineDash([]);
        }

        // Draw skills area
        if (this.skillData.length > 0) {
            ctx.beginPath();
            for (let i = 0; i <= n; i++) {
                const pt = this.getPoint(i % n, this.skillData[i % n] || 0, this.levels);
                if (i === 0) ctx.moveTo(pt.x, pt.y);
                else ctx.lineTo(pt.x, pt.y);
            }
            ctx.closePath();
            ctx.fillStyle = this.colors.skill;
            ctx.fill();
            ctx.strokeStyle = this.colors.skillBorder;
            ctx.lineWidth = 2.5;
            ctx.stroke();

            // Draw skill dots
            for (let i = 0; i < n; i++) {
                const pt = this.getPoint(i, this.skillData[i] || 0, this.levels);
                ctx.beginPath();
                ctx.arc(pt.x, pt.y, 4, 0, Math.PI * 2);
                ctx.fillStyle = this.colors.skillBorder;
                ctx.fill();
                ctx.beginPath();
                ctx.arc(pt.x, pt.y, 2, 0, Math.PI * 2);
                ctx.fillStyle = this.colors.dot;
                ctx.fill();
            }
        }

        // Draw labels
        ctx.font = `500 ${11 * 2}px Inter, sans-serif`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        for (let i = 0; i < n; i++) {
            const angle = (Math.PI * 2 * i / n) - Math.PI / 2;
            const labelR = this.radius + 30;
            let x = this.cx + labelR * Math.cos(angle);
            let y = this.cy + labelR * Math.sin(angle);

            // Adjust alignment based on position
            if (Math.cos(angle) < -0.1) ctx.textAlign = 'right';
            else if (Math.cos(angle) > 0.1) ctx.textAlign = 'left';
            else ctx.textAlign = 'center';

            ctx.fillStyle = this.colors.label;
            ctx.fillText(this.labels[i], x, y);
        }

        ctx.textAlign = 'center';
    }
}

/**
 * Load radar chart for a user by fetching their skill data from the API.
 */
function loadRadarChart(userId, canvasId, size) {
    fetch(`/api/user/${userId}/skills`)
        .then(r => r.json())
        .then(data => {
            const chart = new RadarChart(canvasId, { size: size || 280 });
            const labels = data.domains.map(d => d.replace('UI/UX ', 'UI/UX\n'));
            const skills = data.domains.map(d => data.skills[d]?.level || 0);
            const learning = data.domains.map(d => data.skills[d]?.learning || 0);
            chart.setData(labels, skills, learning);
        })
        .catch(err => console.error('Radar chart error:', err));
}
