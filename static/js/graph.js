/**
 * SynapseMap — Force-Directed Graph Engine
 * Custom physics simulation for the knowledge network visualization.
 * Renders nodes (users) and edges (connections) with interactive controls.
 */

class NetworkGraph {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;

        this.ctx = this.canvas.getContext('2d');
        this.nodes = [];
        this.edges = [];
        this.nodeMap = {};

        // Interaction state
        this.selectedNode = null;
        this.hoveredNode = null;
        this.dragNode = null;
        this.isDragging = false;

        // Camera
        this.offsetX = 0;
        this.offsetY = 0;
        this.zoom = 1;
        this.panStartX = 0;
        this.panStartY = 0;
        this.isPanning = false;

        // Physics config
        this.config = {
            repulsion: 800,
            attraction: 0.008,
            damping: 0.92,
            centerGravity: 0.01,
            maxVelocity: 4,
            minDistance: 50
        };

        this.animId = null;
        this.running = false;

        this.resize();
        this.bindEvents();
    }

    resize() {
        const rect = this.canvas.parentElement.getBoundingClientRect();
        this.canvas.width = rect.width * window.devicePixelRatio;
        this.canvas.height = rect.height * window.devicePixelRatio;
        this.canvas.style.width = rect.width + 'px';
        this.canvas.style.height = rect.height + 'px';
        this.ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
        this.width = rect.width;
        this.height = rect.height;
    }

    loadData(data) {
        this.nodes = data.nodes.map((n, i) => ({
            ...n,
            x: this.width / 2 + (Math.random() - 0.5) * 300,
            y: this.height / 2 + (Math.random() - 0.5) * 300,
            vx: 0,
            vy: 0,
            targetSize: n.size || 12,
            currentSize: 0
        }));

        this.nodeMap = {};
        this.nodes.forEach(n => { this.nodeMap[n.id] = n; });

        this.edges = data.edges.filter(e =>
            this.nodeMap[e.source] && this.nodeMap[e.target]
        ).map(e => ({
            ...e,
            sourceNode: this.nodeMap[e.source],
            targetNode: this.nodeMap[e.target]
        }));

        this.start();
    }

    start() {
        if (this.running) return;
        this.running = true;
        this.tick();
    }

    stop() {
        this.running = false;
        if (this.animId) cancelAnimationFrame(this.animId);
    }

    tick() {
        this.updatePhysics();
        this.draw();
        if (this.running) {
            this.animId = requestAnimationFrame(() => this.tick());
        }
    }

    updatePhysics() {
        const nodes = this.nodes;
        const edges = this.edges;

        // Repulsion between all nodes
        for (let i = 0; i < nodes.length; i++) {
            for (let j = i + 1; j < nodes.length; j++) {
                const a = nodes[i], b = nodes[j];
                let dx = b.x - a.x;
                let dy = b.y - a.y;
                let dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < 1) dist = 1;

                const force = this.config.repulsion / (dist * dist);
                const fx = (dx / dist) * force;
                const fy = (dy / dist) * force;

                a.vx -= fx;
                a.vy -= fy;
                b.vx += fx;
                b.vy += fy;
            }
        }

        // Attraction along edges
        for (const e of edges) {
            const a = e.sourceNode, b = e.targetNode;
            let dx = b.x - a.x;
            let dy = b.y - a.y;
            let dist = Math.sqrt(dx * dx + dy * dy);

            const force = dist * this.config.attraction;
            const fx = (dx / (dist || 1)) * force;
            const fy = (dy / (dist || 1)) * force;

            a.vx += fx;
            a.vy += fy;
            b.vx -= fx;
            b.vy -= fy;
        }

        // Center gravity
        for (const n of nodes) {
            n.vx += (this.width / 2 - n.x) * this.config.centerGravity;
            n.vy += (this.height / 2 - n.y) * this.config.centerGravity;
        }

        // Apply velocity with damping
        for (const n of nodes) {
            if (n === this.dragNode) continue;

            n.vx *= this.config.damping;
            n.vy *= this.config.damping;

            // Clamp velocity
            const speed = Math.sqrt(n.vx * n.vx + n.vy * n.vy);
            if (speed > this.config.maxVelocity) {
                n.vx = (n.vx / speed) * this.config.maxVelocity;
                n.vy = (n.vy / speed) * this.config.maxVelocity;
            }

            n.x += n.vx;
            n.y += n.vy;

            // Animate node size
            n.currentSize += (n.targetSize - n.currentSize) * 0.1;
        }
    }

    draw() {
        const ctx = this.ctx;
        ctx.save();
        ctx.clearRect(0, 0, this.width, this.height);

        // Apply camera transform
        ctx.translate(this.offsetX, this.offsetY);
        ctx.scale(this.zoom, this.zoom);

        // Draw edges
        for (const e of this.edges) {
            const a = e.sourceNode, b = e.targetNode;
            const isHighlighted = this.selectedNode &&
                (this.selectedNode.id === a.id || this.selectedNode.id === b.id);

            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.strokeStyle = isHighlighted
                ? (e.color || '#4361ee')
                : `rgba(255, 255, 255, 0.06)`;
            ctx.lineWidth = isHighlighted ? 2 : 1;
            ctx.stroke();

            // Skill label on highlighted edges
            if (isHighlighted && e.skill) {
                const mx = (a.x + b.x) / 2;
                const my = (a.y + b.y) / 2;
                ctx.font = '10px Inter, sans-serif';
                ctx.fillStyle = 'rgba(255,255,255,0.5)';
                ctx.textAlign = 'center';
                ctx.fillText(e.skill, mx, my - 6);
            }
        }

        // Draw nodes
        for (const n of this.nodes) {
            const r = n.currentSize;
            const isSelected = this.selectedNode && this.selectedNode.id === n.id;
            const isHovered = this.hoveredNode && this.hoveredNode.id === n.id;
            const isConnected = this.selectedNode && this.edges.some(e =>
                (e.sourceNode.id === this.selectedNode.id && e.targetNode.id === n.id) ||
                (e.targetNode.id === this.selectedNode.id && e.sourceNode.id === n.id)
            );

            // Node glow
            if (isSelected || isHovered) {
                ctx.beginPath();
                ctx.arc(n.x, n.y, r + 8, 0, Math.PI * 2);
                const glow = ctx.createRadialGradient(n.x, n.y, r, n.x, n.y, r + 8);
                glow.addColorStop(0, n.color + '40');
                glow.addColorStop(1, 'transparent');
                ctx.fillStyle = glow;
                ctx.fill();
            }

            // Node circle
            ctx.beginPath();
            ctx.arc(n.x, n.y, r, 0, Math.PI * 2);

            let alpha = '80';
            if (isSelected) alpha = 'ff';
            else if (isConnected) alpha = 'cc';
            else if (this.selectedNode) alpha = '30';

            ctx.fillStyle = n.color + alpha;
            ctx.fill();
            ctx.strokeStyle = n.color;
            ctx.lineWidth = isSelected ? 2.5 : 1.5;
            ctx.stroke();

            // Initials
            if (r > 6) {
                ctx.font = `600 ${Math.max(8, r * 0.7)}px Space Grotesk, sans-serif`;
                ctx.fillStyle = 'rgba(255,255,255,0.9)';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText(n.initials, n.x, n.y);
            }

            // Name label on hover/select
            if (isSelected || isHovered) {
                ctx.font = '12px Inter, sans-serif';
                ctx.fillStyle = '#e8e8ed';
                ctx.textAlign = 'center';
                ctx.fillText(n.name, n.x, n.y + r + 16);

                ctx.font = '10px Inter, sans-serif';
                ctx.fillStyle = '#9898a8';
                ctx.fillText(n.college, n.x, n.y + r + 30);
            }
        }

        ctx.restore();
    }

    // ── Event Handling ──

    bindEvents() {
        this.canvas.addEventListener('mousedown', (e) => this.onMouseDown(e));
        this.canvas.addEventListener('mousemove', (e) => this.onMouseMove(e));
        this.canvas.addEventListener('mouseup', () => this.onMouseUp());
        this.canvas.addEventListener('wheel', (e) => this.onWheel(e));
        this.canvas.addEventListener('click', (e) => this.onClick(e));
        window.addEventListener('resize', () => {
            this.resize();
            this.draw();
        });

        // Touch events
        this.canvas.addEventListener('touchstart', (e) => {
            e.preventDefault();
            const touch = e.touches[0];
            this.onMouseDown({ clientX: touch.clientX, clientY: touch.clientY, button: 0 });
        });
        this.canvas.addEventListener('touchmove', (e) => {
            e.preventDefault();
            const touch = e.touches[0];
            this.onMouseMove({ clientX: touch.clientX, clientY: touch.clientY });
        });
        this.canvas.addEventListener('touchend', () => this.onMouseUp());
    }

    getGraphCoords(e) {
        const rect = this.canvas.getBoundingClientRect();
        return {
            x: (e.clientX - rect.left - this.offsetX) / this.zoom,
            y: (e.clientY - rect.top - this.offsetY) / this.zoom
        };
    }

    findNodeAt(gx, gy) {
        for (let i = this.nodes.length - 1; i >= 0; i--) {
            const n = this.nodes[i];
            const dx = gx - n.x;
            const dy = gy - n.y;
            if (dx * dx + dy * dy < (n.currentSize + 4) * (n.currentSize + 4)) {
                return n;
            }
        }
        return null;
    }

    onMouseDown(e) {
        const { x, y } = this.getGraphCoords(e);
        const node = this.findNodeAt(x, y);

        if (node) {
            this.dragNode = node;
            this.isDragging = false;
        } else {
            this.isPanning = true;
            this.panStartX = e.clientX - this.offsetX;
            this.panStartY = e.clientY - this.offsetY;
        }
    }

    onMouseMove(e) {
        const { x, y } = this.getGraphCoords(e);

        if (this.dragNode) {
            this.isDragging = true;
            this.dragNode.x = x;
            this.dragNode.y = y;
            this.dragNode.vx = 0;
            this.dragNode.vy = 0;
        } else if (this.isPanning) {
            this.offsetX = e.clientX - this.panStartX;
            this.offsetY = e.clientY - this.panStartY;
        } else {
            const node = this.findNodeAt(x, y);
            this.hoveredNode = node;
            this.canvas.style.cursor = node ? 'pointer' : 'grab';
        }
    }

    onMouseUp() {
        if (this.dragNode && !this.isDragging) {
            // It was a click, not a drag
            this.selectedNode = this.selectedNode === this.dragNode ? null : this.dragNode;
            this.onNodeSelect(this.selectedNode);
        }
        this.dragNode = null;
        this.isDragging = false;
        this.isPanning = false;
    }

    onClick(e) {
        const { x, y } = this.getGraphCoords(e);
        const node = this.findNodeAt(x, y);
        if (!node && !this.isDragging) {
            this.selectedNode = null;
            this.onNodeSelect(null);
        }
    }

    onWheel(e) {
        e.preventDefault();
        const delta = e.deltaY > 0 ? 0.95 : 1.05;
        const newZoom = Math.max(0.3, Math.min(3, this.zoom * delta));

        // Zoom toward cursor
        const rect = this.canvas.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const my = e.clientY - rect.top;

        this.offsetX = mx - (mx - this.offsetX) * (newZoom / this.zoom);
        this.offsetY = my - (my - this.offsetY) * (newZoom / this.zoom);
        this.zoom = newZoom;
    }

    onNodeSelect(node) {
        // Override this to update sidebar
        const event = new CustomEvent('nodeselect', { detail: node });
        document.dispatchEvent(event);
    }
}

/**
 * Initialize the graph on the graph page.
 */
function initNetworkGraph(canvasId) {
    const graph = new NetworkGraph(canvasId);

    fetch('/api/graph-data')
        .then(r => r.json())
        .then(data => {
            graph.loadData(data);

            // Update stats
            const nodesEl = document.getElementById('graph-nodes-count');
            const edgesEl = document.getElementById('graph-edges-count');
            if (nodesEl) nodesEl.textContent = data.nodes.length;
            if (edgesEl) edgesEl.textContent = data.edges.length;
        })
        .catch(err => console.error('Graph data error:', err));

    return graph;
}
