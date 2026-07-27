# SynapseMap — Live Knowledge Flow & Micro-Mentorship Network

> IBM Z Summit 2026 | "The summit ends. The network stays."

[![Python](https://img.shields.io/badge/Python-3.9+-blue)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## Project Overview

**SynapseMap** is a real-time knowledge networking platform designed for the IBM Z Summit 2026. It transforms 500+ disconnected attendees into a living, visual knowledge network where skills flow from those who have them to those who need them.

Unlike traditional event tools such as registration forms and certificate generators, SynapseMap addresses the biggest wasted resource at any summit: the knowledge sitting inside other attendees' heads that never gets shared.

---

## Problem Statement

At a 500-person student tech summit:

- A 4th-year student who has mastered Docker sits three rows behind a 2nd-year struggling with it. They never meet.
- Attendees have diverse skills but no way to discover complementary matches.
- Networking sessions are unstructured and largely unproductive.
- Post-event, all connections and knowledge exchanges are lost and forgotten.

**The result:** Massive knowledge waste. The most valuable resource at the summit — the collective expertise of its attendees — goes completely untapped.

---

## Features

### Skill DNA Profile
- Rate your proficiency across 8 technology domains (1–5 stars)
- Mark your learning goals with priority levels
- Radar chart visualization of your skill fingerprint

### Smart Matching Algorithm
- Skill-gap scoring formula: `Match Score = Sum (Teacher's Level x Learner's Priority)`
- Identifies individuals whose strengths fill your knowledge gaps, and vice versa
- Displays compatibility percentage and specific teachable topics
- Returns top 12 matches ranked by value

### Synapse Sessions — Micro-Mentorship
- Send synapse requests to matched users
- Accept or decline incoming requests
- Complete 15-minute sessions during event breaks
- Both parties rate the session, forming a connection in the network graph
- Earn Synapse Points: teaching earns 15 points, learning earns 10 points

### Live Knowledge Network Graph
- Full-screen, interactive force-directed graph visualization
- Each attendee is represented as a node, color-coded by strongest skill domain
- Each completed session creates a connection edge between nodes
- Physics simulation: nodes attract and repel naturally, forming knowledge clusters
- Supports click, drag, zoom, and pan interactions
- Click any node to view the user's profile details

### Leaderboard
- Knowledge champions ranked by Synapse Points
- Filter by: Overall, Top Teachers, Fast Learners
- Updates in real time as sessions are completed

### Admin Dashboard
- Summit-wide statistics at a glance
- Skill demand vs. supply analysis — identifies domain gaps
- College participation breakdown
- Full participant table with sorting

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend | Python 3 + Flask | Web server, routing, API endpoints |
| Database | SQLite + SQLAlchemy | Data persistence and ORM |
| Authentication | Flask-Login + Werkzeug | Session management and password hashing |
| Frontend | HTML5, Vanilla CSS, Vanilla JS | UI rendering with no third-party frameworks |
| Graph Engine | Custom Canvas physics engine | Force-directed network visualization |
| Radar Charts | Custom Canvas renderer | Skill profile visualization |
| Particles | Custom Canvas animation | Background animation effect |
| Typography | Google Fonts (Space Grotesk, Inter, JetBrains Mono) | Font rendering |

No paid APIs. No npm packages. Fully self-hostable. Runs offline.

---

## Setup Instructions

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone https://github.com/MinovKJ/synapsemap.git
cd synapsemap

# Create a virtual environment (recommended)
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

### Access

Open your browser and navigate to: **http://localhost:5000**

### Demo Accounts

The application auto-seeds 15 demo participants on first run.

| Email | Password | Role |
|-------|----------|------|
| arjun@demo.com | demo123 | Admin |
| priya@demo.com | demo123 | User |
| rahul@demo.com | demo123 | User |

---

## Project Structure

```
synapsemap/
├── app.py                  # Flask application — routes, API, config, seed data
├── models.py               # SQLAlchemy models (User, Skill, Request, Session, Connection)
├── matcher.py              # Skill-gap matching algorithm
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── static/
│   ├── css/
│   │   └── style.css       # Complete design system
│   └── js/
│       ├── app.js          # UI logic, leaderboard, modals, animations
│       ├── graph.js        # Force-directed graph physics engine
│       ├── radar.js        # Radar chart Canvas renderer
│       └── particles.js    # Particle background animation
├── templates/
│   ├── base.html           # Base layout with navigation
│   ├── index.html          # Landing page with live stats
│   ├── register.html       # Skill DNA registration form
│   ├── login.html          # Login page
│   ├── profile.html        # User profile with radar chart
│   ├── matches.html        # Top matches with request modal
│   ├── graph.html          # Full-screen network graph
│   ├── leaderboard.html    # Rankings page
│   └── admin/
│       └── dashboard.html  # Admin analytics dashboard
└── database/
    └── summit.db           # SQLite database (auto-created on first run)
```

---

## Future Scope

1. **QR Code Integration** — Scan QR codes in person to verify that mentorship sessions took place
2. **AI-Enhanced Matching** — Apply NLP to bios and project descriptions for deeper compatibility scoring
3. **Session Scheduling** — Auto-suggest time slots during event breaks, integrated with the event calendar
4. **Knowledge Trail** — Post-session recommendations on what to learn next based on updated skill graph
5. **Cross-Event Persistence** — Attendees retain their skill profiles across multiple IBM Z events
6. **WebSocket Real-Time** — Upgrade from polling to WebSockets for instant graph and leaderboard updates
7. **Mobile PWA** — Progressive Web App support for an offline-first mobile experience
8. **Export and Analytics** — PDF reports on knowledge flow and skill gap analysis for organizers
9. **Gamification** — Achievement badges for milestones such as first session, five connections, and bridge builder
10. **Multi-Event Support** — Run SynapseMap across different IBM Z events with shared user profiles

---

## Design Decisions

### Why a custom graph engine instead of D3.js?
Zero external dependencies. The custom physics engine is lightweight at approximately 200 lines, runs at 60fps, and demonstrates deeper technical understanding than importing a third-party library.

### Why SQLite instead of PostgreSQL?
For a summit event, SQLite is appropriate — zero setup, file-based, and portable. For 500 users, performance is more than adequate. Migration to PostgreSQL for production is straightforward via SQLAlchemy.

### Why no React or Vue?
Vanilla JavaScript with custom Canvas rendering demonstrates real engineering ability. The entire frontend is approximately 600 lines of JavaScript with zero external dependencies.

### Why skill-gap matching over random networking?
Random networking is proven ineffective at conferences. Skill-gap matching ensures every connection has mutual value — both parties gain something. The algorithm runs in O(n squared) time, which is fast for 500 users.

---

## License

This project was built for the IBM Z Student Club Technical Project submission.

---

Built for IBM Z Summit 2026.
