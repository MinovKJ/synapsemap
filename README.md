# 🧠 SynapseMap — Live Knowledge Flow & Micro-Mentorship Network

> *IBM Z Summit 2026 | "The summit ends. The network stays."*

[![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey?logo=flask)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 📋 Project Overview

**SynapseMap** is a real-time knowledge networking platform designed for the IBM Z Summit 2026. It transforms 500+ disconnected attendees into a **living, visual knowledge network** where skills flow from those who have them to those who need them.

Unlike traditional event tools (registration forms, certificate generators), SynapseMap tackles the **biggest wasted resource at any summit**: the knowledge sitting inside other attendees' heads that never gets shared.

---

## 🎯 Problem Statement

At a 500-person student tech summit:

- A 4th-year student who's mastered Docker sits 3 rows behind a 2nd-year struggling with it. **They never meet.**
- Attendees have diverse skills but **no way to discover** complementary matches.
- Networking sessions are awkward, random, and unstructured.
- Post-event, all connections and knowledge exchanges are **lost and forgotten.**

**The result:** Massive knowledge waste. The most valuable resource at the summit — the collective expertise of its attendees — goes completely untapped.

---

## ✨ Features

### 🧬 Skill DNA Profile
- Rate your proficiency across 8 tech domains (1-5 stars)
- Mark your learning goals with priority levels
- Beautiful radar chart visualization of your skill fingerprint

### 🔗 Smart Matching Algorithm
- Proprietary skill-gap scoring: `Match Score = Σ (Teacher's Level × Learner's Priority)`
- Finds people where one person's strength fills the other's gap
- Shows compatibility percentage + specific teachable topics
- Returns top 12 matches ranked by value

### 🤝 Synapse Sessions (Micro-Mentorship)
- Send "Synapse Requests" to your matches
- Accept/decline incoming requests
- Complete 15-minute sessions during event breaks
- Both parties rate the session → connection forms in the network
- Earn Synapse Points (teaching earns 15, learning earns 10)

### 🌐 Live Knowledge Network Graph
- Full-screen, interactive **force-directed graph** visualization
- Every attendee = a glowing node (color-coded by strongest skill)
- Every completed session = a pulsing connection edge
- Physics simulation: nodes attract/repel naturally, clusters form
- Click, drag, zoom, and pan to explore
- Click any node to view profile details

### 🏆 Leaderboard
- "Knowledge Champions" ranked by Synapse Points
- Filter by: Overall, Top Teachers, Fast Learners
- Real-time updates as sessions complete

### 📊 Admin Dashboard
- Summit-wide statistics at a glance
- **Skill Demand vs Supply** — identifies gaps (e.g., "62 want to learn Mainframes, only 8 can teach")
- College participation breakdown
- Full participant table with sorting

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | Python 3 + Flask | Web server, routing, API |
| **Database** | SQLite + SQLAlchemy | Data persistence, ORM |
| **Auth** | Flask-Login + Werkzeug | Session management, password hashing |
| **Frontend** | HTML5, Vanilla CSS, Vanilla JS | UI rendering, no frameworks |
| **Graph Engine** | Custom Canvas physics engine | Force-directed network visualization |
| **Radar Charts** | Custom Canvas renderer | Skill profile visualization |
| **Particles** | Custom Canvas animation | Neural network background effect |
| **Fonts** | Google Fonts (Space Grotesk, Inter, JetBrains Mono) | Typography |

> **Zero paid APIs. Zero npm packages. Fully self-hostable. Works offline.**

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/synapsemap.git
cd synapsemap

# 2. Create a virtual environment (recommended)
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

### Access

Open your browser and navigate to: **http://localhost:5000**

### Demo Accounts

The app auto-seeds 15 demo participants on first run:

| Email | Password | Role |
|-------|----------|------|
| arjun@demo.com | demo123 | Admin |
| priya@demo.com | demo123 | User |
| rahul@demo.com | demo123 | User |
| *(any firstname)@demo.com* | demo123 | User |

---

## 📁 Project Structure

```
synapsemap/
├── app.py                 # Flask app — routes, API, config, seed data
├── models.py              # SQLAlchemy models (User, Skill, Request, Session, Connection)
├── matcher.py             # Skill-gap matching algorithm
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── static/
│   ├── css/
│   │   └── style.css      # Complete design system (dark neural theme)
│   └── js/
│       ├── app.js          # UI logic, leaderboard, modals, animations
│       ├── graph.js        # Force-directed graph physics engine
│       ├── radar.js        # Radar chart Canvas renderer
│       └── particles.js    # Neural particle background
├── templates/
│   ├── base.html           # Base layout with nav + particles
│   ├── index.html          # Landing page with stats
│   ├── register.html       # Skill DNA registration form
│   ├── login.html          # Login page
│   ├── profile.html        # User profile with radar chart
│   ├── matches.html        # Top matches with request modal
│   ├── graph.html          # Full-screen network graph
│   ├── leaderboard.html    # Knowledge champions ranking
│   └── admin/
│       └── dashboard.html  # Admin analytics dashboard
└── database/
    └── summit.db           # SQLite database (auto-created)
```

---

## 🔮 Future Scope

1. **QR Code Integration** — Scan each other's QR codes in person to verify mentorship sessions happened
2. **AI-Enhanced Matching** — Use NLP on bios and project descriptions for deeper compatibility scoring
3. **Session Scheduling** — Auto-suggest time slots during event breaks, integrated with event calendar
4. **Knowledge Trail** — Post-session, auto-recommend "what to learn next" based on your updated skill graph
5. **Cross-Event Persistence** — Attendees keep their skill profiles across multiple IBM Z events
6. **WebSocket Real-Time** — Upgrade from polling to WebSockets for instant graph/leaderboard updates
7. **Mobile PWA** — Progressive Web App support for offline-first mobile experience
8. **Export & Analytics** — PDF reports on knowledge flow, skill gap analysis for organizers
9. **Gamification** — Achievement badges for milestones (First Session, 5 Connections, Bridge Builder)
10. **Multi-Event Support** — Run SynapseMap across different IBM Z events with shared user profiles

---

## 📊 Design Decisions

### Why a custom graph engine instead of D3.js?
Zero external dependencies. The custom physics engine is lightweight (~200 lines), runs at 60fps, and demonstrates deeper technical understanding than importing a library.

### Why SQLite instead of PostgreSQL?
For a summit event, SQLite is perfect — zero setup, file-based, portable. For 500 users, performance is more than adequate. Easy migration to PostgreSQL for production via SQLAlchemy.

### Why no React/Vue?
The task emphasizes building skills, not importing frameworks. Vanilla JS with custom Canvas rendering demonstrates real engineering ability. The entire frontend is ~600 lines of JS with zero dependencies.

### Why skill-gap matching over random networking?
Random speed-networking is proven ineffective at conferences. Skill-gap matching ensures every connection has **mutual value** — both parties learn something. The algorithm is O(n²) which is fast for 500 users.

---

## 📜 License

This project is built for the IBM Z Student Club Technical Project submission.

---

*Built with 🧠 for IBM Z Summit 2026*
