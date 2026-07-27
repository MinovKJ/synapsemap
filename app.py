"""
SynapseMap — IBM Z Summit 2026
Live Knowledge Flow & Micro-Mentorship Network
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import (db, User, UserSkill, SynapseRequest, SynapseSession,
                    Connection, SKILL_DOMAINS, DOMAIN_COLORS, DOMAIN_ICONS)
from matcher import get_top_matches, calculate_match_score
from datetime import datetime
import os
import random

# ── App Configuration ──────────────────────────────────────────────

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'synapsemap-ibm-z-summit-2026')
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database', 'summit.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.context_processor
def inject_globals():
    """Make skill domains and colors available in all templates."""
    return {
        'skill_domains': SKILL_DOMAINS,
        'domain_colors': DOMAIN_COLORS,
        'domain_icons': DOMAIN_ICONS
    }


# ── Helper ─────────────────────────────────────────────────────────

def _domain_key(domain):
    """Convert domain name to a safe form key."""
    return domain.lower().replace(' ', '_').replace('/', '_').replace('&', 'and')


# ── Page Routes ────────────────────────────────────────────────────

@app.route('/')
def index():
    total_users = User.query.count()
    total_sessions = SynapseSession.query.filter_by(completed=True).count()
    total_connections = Connection.query.count()
    # Count total skills shared (sum of completed sessions)
    skills_shared = total_sessions  # each session = 1 skill shared
    return render_template('index.html',
                           total_users=total_users,
                           total_sessions=total_sessions,
                           total_connections=total_connections,
                           skills_shared=skills_shared)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('my_profile'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        college = request.form.get('college', '').strip()
        year = request.form.get('year', '')
        bio = request.form.get('bio', '').strip()

        # Validation
        if not all([name, email, password, college, year]):
            flash('Please fill in all required fields.', 'error')
            return render_template('register.html')

        if len(password) < 4:
            flash('Password must be at least 4 characters.', 'error')
            return render_template('register.html')

        if User.query.filter_by(email=email).first():
            flash('This email is already registered. Try logging in.', 'error')
            return render_template('register.html')

        # Avatar color from name hash
        colors = list(DOMAIN_COLORS.values())
        avatar_color = colors[hash(name) % len(colors)]

        user = User(
            name=name, email=email, college=college,
            year=year, bio=bio, avatar_color=avatar_color
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        # Save skill levels and learning goals
        for domain in SKILL_DOMAINS:
            key = _domain_key(domain)
            skill_level = int(request.form.get(f'skill_{key}', 0))
            learn_level = int(request.form.get(f'learn_{key}', 0))

            if skill_level > 0:
                db.session.add(UserSkill(
                    user_id=user.id, domain=domain,
                    level=min(skill_level, 5), is_learning=False
                ))
            if learn_level > 0:
                db.session.add(UserSkill(
                    user_id=user.id, domain=domain,
                    level=min(learn_level, 5), is_learning=True
                ))

        db.session.commit()
        login_user(user)
        flash('Welcome to SynapseMap! Your Skill DNA has been created.', 'success')
        return redirect(url_for('my_profile'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('my_profile'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(next_page or url_for('my_profile'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/profile')
@login_required
def my_profile():
    pending_requests = SynapseRequest.query.filter_by(
        receiver_id=current_user.id, status='pending'
    ).order_by(SynapseRequest.created_at.desc()).all()

    sent_requests = SynapseRequest.query.filter_by(
        sender_id=current_user.id, status='pending'
    ).order_by(SynapseRequest.created_at.desc()).all()

    active_sessions = SynapseSession.query.filter(
        ((SynapseSession.teacher_id == current_user.id) |
         (SynapseSession.learner_id == current_user.id)),
        SynapseSession.completed == False
    ).all()

    completed_sessions = SynapseSession.query.filter(
        ((SynapseSession.teacher_id == current_user.id) |
         (SynapseSession.learner_id == current_user.id)),
        SynapseSession.completed == True
    ).order_by(SynapseSession.completed_at.desc()).limit(10).all()

    return render_template('profile.html',
                           user=current_user,
                           pending_requests=pending_requests,
                           sent_requests=sent_requests,
                           active_sessions=active_sessions,
                           completed_sessions=completed_sessions,
                           is_own_profile=True)


@app.route('/profile/<int:user_id>')
def user_profile(user_id):
    user = User.query.get_or_404(user_id)
    match_data = None
    if current_user.is_authenticated and current_user.id != user_id:
        match_data = calculate_match_score(current_user, user)
    is_own = current_user.is_authenticated and current_user.id == user_id
    return render_template('profile.html',
                           user=user,
                           match_data=match_data,
                           is_own_profile=is_own)


@app.route('/matches')
@login_required
def matches():
    top_matches = get_top_matches(current_user, limit=12)
    return render_template('matches.html', matches=top_matches)


@app.route('/request', methods=['POST'])
@login_required
def send_request():
    receiver_id = int(request.form.get('receiver_id', 0))
    skill_domain = request.form.get('skill_domain', '')
    message = request.form.get('message', '')

    if receiver_id == current_user.id:
        flash('You cannot send a request to yourself.', 'error')
        return redirect(url_for('matches'))

    receiver = User.query.get(receiver_id)
    if not receiver:
        flash('User not found.', 'error')
        return redirect(url_for('matches'))

    # Check for existing pending request in either direction
    existing = SynapseRequest.query.filter(
        ((SynapseRequest.sender_id == current_user.id) &
         (SynapseRequest.receiver_id == receiver_id)) |
        ((SynapseRequest.sender_id == receiver_id) &
         (SynapseRequest.receiver_id == current_user.id)),
        SynapseRequest.status == 'pending'
    ).first()

    if existing:
        flash('There is already a pending request between you two.', 'info')
        return redirect(url_for('matches'))

    req = SynapseRequest(
        sender_id=current_user.id,
        receiver_id=receiver_id,
        skill_domain=skill_domain,
        message=message
    )
    db.session.add(req)
    db.session.commit()
    flash(f'Synapse request sent to {receiver.name}!', 'success')
    return redirect(url_for('matches'))


@app.route('/request/<int:request_id>/respond', methods=['POST'])
@login_required
def respond_request(request_id):
    req = SynapseRequest.query.get_or_404(request_id)
    if req.receiver_id != current_user.id:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('my_profile'))

    action = request.form.get('action')

    if action == 'accept':
        req.status = 'accepted'

        # Determine who teaches based on skill levels
        sender_skill = req.sender.get_skill_level(req.skill_domain)
        receiver_skill = req.receiver.get_skill_level(req.skill_domain)

        if sender_skill >= receiver_skill:
            teacher_id = req.sender_id
            learner_id = req.receiver_id
        else:
            teacher_id = req.receiver_id
            learner_id = req.sender_id

        session_obj = SynapseSession(
            request_id=req.id,
            teacher_id=teacher_id,
            learner_id=learner_id,
            skill_domain=req.skill_domain
        )
        db.session.add(session_obj)
        flash(f'Synapse session created for {req.skill_domain}! Meet up and learn.', 'success')

    elif action == 'decline':
        req.status = 'declined'
        flash('Request declined.', 'info')

    db.session.commit()
    return redirect(url_for('my_profile'))


@app.route('/session/<int:session_id>/complete', methods=['POST'])
@login_required
def complete_session(session_id):
    sess = SynapseSession.query.get_or_404(session_id)

    if current_user.id not in [sess.teacher_id, sess.learner_id]:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('my_profile'))

    rating = int(request.form.get('rating', 5))
    rating = max(1, min(5, rating))
    notes = request.form.get('notes', '')

    if current_user.id == sess.teacher_id:
        sess.rating_by_teacher = rating
    else:
        sess.rating_by_learner = rating

    if sess.notes and notes:
        sess.notes = sess.notes + '\n' + notes
    elif notes:
        sess.notes = notes

    # Complete if both have rated
    if sess.rating_by_teacher > 0 and sess.rating_by_learner > 0:
        sess.completed = True
        sess.completed_at = datetime.utcnow()

        # Award synapse points
        teacher = db.session.get(User, sess.teacher_id)
        learner = db.session.get(User, sess.learner_id)
        teacher.synapse_points += 15
        teacher.sessions_as_teacher += 1
        learner.synapse_points += 10
        learner.sessions_as_learner += 1

        # Create connection in the graph
        conn = Connection(
            user1_id=sess.teacher_id,
            user2_id=sess.learner_id,
            skill_domain=sess.skill_domain
        )
        db.session.add(conn)

        # Update request status
        sess.request.status = 'completed'

        flash('🎉 Synapse session completed! A new connection has formed in the network.', 'success')
    else:
        flash('Rating submitted! Waiting for the other person to rate.', 'info')

    db.session.commit()
    return redirect(url_for('my_profile'))


@app.route('/graph')
def graph_view():
    return render_template('graph.html')


@app.route('/leaderboard')
def leaderboard():
    return render_template('leaderboard.html')


@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Admin access required.', 'error')
        return redirect(url_for('index'))

    users = User.query.order_by(User.created_at.desc()).all()
    total_sessions = SynapseSession.query.filter_by(completed=True).count()
    total_connections = Connection.query.count()
    pending_requests = SynapseRequest.query.filter_by(status='pending').count()

    # Skill demand vs supply analysis
    skill_stats = {}
    for domain in SKILL_DOMAINS:
        teachers = UserSkill.query.filter_by(
            domain=domain, is_learning=False
        ).filter(UserSkill.level >= 3).count()
        learners = UserSkill.query.filter_by(
            domain=domain, is_learning=True
        ).filter(UserSkill.level >= 3).count()
        skill_stats[domain] = {'teachers': teachers, 'learners': learners}

    # College participation
    college_stats = db.session.query(
        User.college, db.func.count(User.id)
    ).group_by(User.college).order_by(
        db.func.count(User.id).desc()
    ).all()

    return render_template('admin/dashboard.html',
                           users=users,
                           total_users=len(users),
                           total_sessions=total_sessions,
                           total_connections=total_connections,
                           pending_requests=pending_requests,
                           skill_stats=skill_stats,
                           college_stats=college_stats)


# ── API Endpoints ──────────────────────────────────────────────────

@app.route('/api/graph-data')
def api_graph_data():
    """Return all nodes and edges for the force-directed graph."""
    users = User.query.all()
    connections = Connection.query.all()

    nodes = []
    for u in users:
        strongest = u.strongest_domain()
        nodes.append({
            'id': u.id,
            'name': u.name,
            'college': u.college,
            'strongest_skill': strongest,
            'color': DOMAIN_COLORS.get(strongest, '#4361ee'),
            'size': max(8, 8 + u.synapse_points * 0.15),
            'points': u.synapse_points,
            'initials': u.get_initials()
        })

    edges = []
    for c in connections:
        edges.append({
            'source': c.user1_id,
            'target': c.user2_id,
            'skill': c.skill_domain,
            'color': DOMAIN_COLORS.get(c.skill_domain, '#4361ee'),
            'strength': c.strength
        })

    return jsonify({'nodes': nodes, 'edges': edges})


@app.route('/api/user/<int:user_id>/skills')
def api_user_skills(user_id):
    """Return skill data for radar chart rendering."""
    user = User.query.get_or_404(user_id)
    skills_data = user.get_skills_dict()
    return jsonify({
        'name': user.name,
        'domains': SKILL_DOMAINS,
        'skills': skills_data,
        'colors': DOMAIN_COLORS
    })


@app.route('/api/stats')
def api_stats():
    """Return summit-wide statistics."""
    return jsonify({
        'total_users': User.query.count(),
        'total_sessions': SynapseSession.query.filter_by(completed=True).count(),
        'total_connections': Connection.query.count(),
        'skills_shared': SynapseSession.query.filter_by(completed=True).count()
    })


@app.route('/api/leaderboard')
def api_leaderboard():
    """Return leaderboard data, filterable by category."""
    category = request.args.get('category', 'overall')

    if category == 'teachers':
        users = User.query.order_by(User.sessions_as_teacher.desc()).limit(20).all()
    elif category == 'learners':
        users = User.query.order_by(User.sessions_as_learner.desc()).limit(20).all()
    else:
        users = User.query.order_by(User.synapse_points.desc()).limit(20).all()

    data = []
    for rank, u in enumerate(users, 1):
        data.append({
            'rank': rank,
            'id': u.id,
            'name': u.name,
            'college': u.college,
            'points': u.synapse_points,
            'sessions_taught': u.sessions_as_teacher,
            'sessions_learned': u.sessions_as_learner,
            'strongest_skill': u.strongest_domain(),
            'color': DOMAIN_COLORS.get(u.strongest_domain(), '#4361ee'),
            'initials': u.get_initials()
        })

    return jsonify(data)


# ── Seed Data ──────────────────────────────────────────────────────

def seed_database():
    """Populate with demo participants for an impressive first load."""
    if User.query.count() > 0:
        return

    sample_users = [
        {'name': 'Arjun Kumar', 'email': 'arjun@demo.com',
         'college': 'VIT Vellore', 'year': '3rd Year',
         'bio': 'Full-stack developer passionate about cloud computing',
         'skills': {'Programming': 5, 'Cloud Computing': 4, 'DevOps': 3, 'Databases': 4},
         'learning': {'AI & ML': 4, 'Mainframes': 3, 'Cybersecurity': 2}},

        {'name': 'Priya Sharma', 'email': 'priya@demo.com',
         'college': 'SRM Chennai', 'year': '4th Year',
         'bio': 'AI/ML researcher with a love for data science',
         'skills': {'AI & ML': 5, 'Programming': 4, 'Databases': 3},
         'learning': {'Cloud Computing': 4, 'DevOps': 3, 'UI/UX Design': 2}},

        {'name': 'Rahul Patel', 'email': 'rahul@demo.com',
         'college': 'BITS Pilani', 'year': '2nd Year',
         'bio': 'Mainframe enthusiast and systems thinker',
         'skills': {'Mainframes': 5, 'Databases': 4, 'Cybersecurity': 3},
         'learning': {'Programming': 4, 'Cloud Computing': 3, 'AI & ML': 5}},

        {'name': 'Sneha Nair', 'email': 'sneha@demo.com',
         'college': 'NIT Trichy', 'year': '3rd Year',
         'bio': 'DevOps engineer who automates everything',
         'skills': {'DevOps': 5, 'Cloud Computing': 4, 'Programming': 3, 'Cybersecurity': 2},
         'learning': {'AI & ML': 3, 'UI/UX Design': 4, 'Mainframes': 2}},

        {'name': 'Deepak Singh', 'email': 'deepak@demo.com',
         'college': 'IIT Delhi', 'year': '4th Year',
         'bio': 'Security researcher and CTF player',
         'skills': {'Cybersecurity': 5, 'Programming': 4, 'Mainframes': 3, 'DevOps': 2},
         'learning': {'AI & ML': 4, 'Cloud Computing': 3, 'UI/UX Design': 2}},

        {'name': 'Ananya Roy', 'email': 'ananya@demo.com',
         'college': 'MIT Manipal', 'year': '2nd Year',
         'bio': 'UI/UX designer who codes on the side',
         'skills': {'UI/UX Design': 5, 'Programming': 3, 'Databases': 2},
         'learning': {'AI & ML': 5, 'Cloud Computing': 4, 'DevOps': 3, 'Cybersecurity': 2}},

        {'name': 'Vikram Menon', 'email': 'vikram@demo.com',
         'college': 'IIIT Hyderabad', 'year': '3rd Year',
         'bio': 'Cloud architect and open source contributor',
         'skills': {'Cloud Computing': 5, 'DevOps': 4, 'Programming': 4, 'Databases': 3},
         'learning': {'Mainframes': 4, 'Cybersecurity': 3, 'AI & ML': 2}},

        {'name': 'Kavya Iyer', 'email': 'kavya@demo.com',
         'college': 'PESIT Bangalore', 'year': '4th Year',
         'bio': 'Database wizard and backend specialist',
         'skills': {'Databases': 5, 'Programming': 4, 'Mainframes': 3, 'Cybersecurity': 2},
         'learning': {'Cloud Computing': 4, 'UI/UX Design': 3, 'DevOps': 3}},

        {'name': 'Aditya Joshi', 'email': 'aditya@demo.com',
         'college': 'COEP Pune', 'year': '2nd Year',
         'bio': 'Beginner developer eager to learn everything',
         'skills': {'Programming': 2, 'Databases': 1},
         'learning': {'Programming': 5, 'Cloud Computing': 5, 'AI & ML': 5, 'DevOps': 4, 'Mainframes': 3}},

        {'name': 'Meera Krishnan', 'email': 'meera@demo.com',
         'college': 'Anna University', 'year': '3rd Year',
         'bio': 'AI researcher focused on natural language processing',
         'skills': {'AI & ML': 4, 'Programming': 4, 'Databases': 3},
         'learning': {'DevOps': 4, 'Cloud Computing': 3, 'Cybersecurity': 3, 'Mainframes': 2}},

        {'name': 'Rohan Gupta', 'email': 'rohan@demo.com',
         'college': 'DTU Delhi', 'year': '3rd Year',
         'bio': 'Competitive programmer turned system designer',
         'skills': {'Programming': 5, 'Databases': 3, 'DevOps': 2},
         'learning': {'Cloud Computing': 5, 'Mainframes': 4, 'Cybersecurity': 3, 'AI & ML': 2}},

        {'name': 'Ishita Verma', 'email': 'ishita@demo.com',
         'college': 'NSIT Delhi', 'year': '4th Year',
         'bio': 'Full-stack with mainframe experience from IBM internship',
         'skills': {'Mainframes': 4, 'Programming': 4, 'Cloud Computing': 3, 'Databases': 3},
         'learning': {'AI & ML': 4, 'UI/UX Design': 3, 'Cybersecurity': 2}},

        {'name': 'Sanjay Reddy', 'email': 'sanjay@demo.com',
         'college': 'JNTU Hyderabad', 'year': '2nd Year',
         'bio': 'Aspiring cloud engineer, love building infrastructure',
         'skills': {'Cloud Computing': 3, 'DevOps': 2, 'Programming': 3},
         'learning': {'Mainframes': 5, 'Databases': 4, 'Cybersecurity': 4, 'AI & ML': 3}},

        {'name': 'Tanya Bose', 'email': 'tanya@demo.com',
         'college': 'Jadavpur University', 'year': '3rd Year',
         'bio': 'Data engineer with a passion for visualization',
         'skills': {'Databases': 4, 'AI & ML': 3, 'Programming': 4, 'UI/UX Design': 2},
         'learning': {'Cloud Computing': 4, 'DevOps': 5, 'Mainframes': 2, 'Cybersecurity': 3}},

        {'name': 'Nikhil Saxena', 'email': 'nikhil@demo.com',
         'college': 'LNM Jaipur', 'year': '4th Year',
         'bio': 'DevSecOps practitioner and automation enthusiast',
         'skills': {'DevOps': 4, 'Cybersecurity': 4, 'Cloud Computing': 3, 'Programming': 3},
         'learning': {'AI & ML': 5, 'Mainframes': 3, 'UI/UX Design': 2, 'Databases': 2}},
    ]

    colors = list(DOMAIN_COLORS.values())

    for i, u_data in enumerate(sample_users):
        user = User(
            name=u_data['name'], email=u_data['email'],
            college=u_data['college'], year=u_data['year'],
            bio=u_data['bio'],
            avatar_color=colors[i % len(colors)],
            synapse_points=random.randint(5, 120),
            sessions_as_teacher=random.randint(0, 6),
            sessions_as_learner=random.randint(0, 6)
        )
        user.set_password('demo123')
        db.session.add(user)
        db.session.flush()

        for domain, level in u_data['skills'].items():
            db.session.add(UserSkill(
                user_id=user.id, domain=domain, level=level, is_learning=False
            ))
        for domain, level in u_data['learning'].items():
            db.session.add(UserSkill(
                user_id=user.id, domain=domain, level=level, is_learning=True
            ))

    db.session.flush()
    all_users = User.query.all()

    # Pre-built connections so the graph looks alive on first load
    sample_connections = [
        (0, 2, 'Mainframes'), (0, 1, 'AI & ML'), (1, 3, 'DevOps'),
        (2, 4, 'Cybersecurity'), (3, 6, 'Cloud Computing'), (4, 5, 'UI/UX Design'),
        (5, 1, 'AI & ML'), (6, 7, 'Databases'), (0, 6, 'Cloud Computing'),
        (2, 9, 'AI & ML'), (7, 10, 'Programming'), (8, 1, 'AI & ML'),
        (3, 11, 'Mainframes'), (9, 4, 'Cybersecurity'), (10, 13, 'DevOps'),
        (11, 12, 'Cloud Computing'), (13, 14, 'Cybersecurity'), (5, 8, 'Programming'),
    ]

    for u1_idx, u2_idx, skill in sample_connections:
        if u1_idx < len(all_users) and u2_idx < len(all_users):
            conn = Connection(
                user1_id=all_users[u1_idx].id,
                user2_id=all_users[u2_idx].id,
                skill_domain=skill
            )
            db.session.add(conn)

    # Make first user admin
    all_users[0].is_admin = True

    db.session.commit()
    print('[+] Database seeded with 15 demo participants and 18 connections')
    print('  Demo login: arjun@demo.com / demo123 (admin)')
    print('  Any demo user: [firstname]@demo.com / demo123')


# ── Initialize ─────────────────────────────────────────────────────

with app.app_context():
    os.makedirs(os.path.join(basedir, 'database'), exist_ok=True)
    db.create_all()
    seed_database()


if __name__ == '__main__':
    print('\n=== SynapseMap -- IBM Z Summit 2026 ===')
    print('   http://localhost:5000\n')
    app.run(debug=True, port=5000)
