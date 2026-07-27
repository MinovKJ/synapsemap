from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

SKILL_DOMAINS = [
    'Programming',
    'Cloud Computing',
    'AI & ML',
    'Mainframes',
    'DevOps',
    'Databases',
    'Cybersecurity',
    'UI/UX Design'
]

DOMAIN_COLORS = {
    'Programming': '#4361ee',
    'Cloud Computing': '#3a86ff',
    'AI & ML': '#8338ec',
    'Mainframes': '#06d6a0',
    'DevOps': '#f4a261',
    'Databases': '#e76f51',
    'Cybersecurity': '#ef476f',
    'UI/UX Design': '#ffd166'
}

DOMAIN_ICONS = {
    'Programming': '💻',
    'Cloud Computing': '☁️',
    'AI & ML': '🧠',
    'Mainframes': '🖥️',
    'DevOps': '⚙️',
    'Databases': '🗄️',
    'Cybersecurity': '🔒',
    'UI/UX Design': '🎨'
}


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    college = db.Column(db.String(200), nullable=False)
    year = db.Column(db.String(20), nullable=False)
    bio = db.Column(db.Text, default='')
    avatar_color = db.Column(db.String(7), default='#4361ee')
    synapse_points = db.Column(db.Integer, default=0)
    sessions_as_teacher = db.Column(db.Integer, default=0)
    sessions_as_learner = db.Column(db.Integer, default=0)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    skills = db.relationship('UserSkill', backref='user', lazy=True,
                             cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_skill_level(self, domain):
        for skill in self.skills:
            if skill.domain == domain and not skill.is_learning:
                return skill.level
        return 0

    def get_learning_priority(self, domain):
        for skill in self.skills:
            if skill.domain == domain and skill.is_learning:
                return skill.level
        return 0

    def strongest_domain(self):
        best = None
        best_level = 0
        for skill in self.skills:
            if not skill.is_learning and skill.level > best_level:
                best = skill.domain
                best_level = skill.level
        return best or 'Programming'

    def get_skills_dict(self):
        result = {}
        for domain in SKILL_DOMAINS:
            result[domain] = {
                'level': self.get_skill_level(domain),
                'learning': self.get_learning_priority(domain)
            }
        return result

    def get_initials(self):
        parts = self.name.strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return self.name[0:2].upper()

    def total_connections(self):
        from sqlalchemy import or_
        return Connection.query.filter(
            or_(Connection.user1_id == self.id, Connection.user2_id == self.id)
        ).count()


class UserSkill(db.Model):
    __tablename__ = 'user_skills'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    domain = db.Column(db.String(50), nullable=False)
    level = db.Column(db.Integer, default=0)
    is_learning = db.Column(db.Boolean, default=False)


class SynapseRequest(db.Model):
    __tablename__ = 'synapse_requests'

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    skill_domain = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text, default='')
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sender = db.relationship('User', foreign_keys=[sender_id],
                             backref=db.backref('sent_requests', lazy=True))
    receiver = db.relationship('User', foreign_keys=[receiver_id],
                               backref=db.backref('received_requests', lazy=True))


class SynapseSession(db.Model):
    __tablename__ = 'synapse_sessions'

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('synapse_requests.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    learner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    skill_domain = db.Column(db.String(50), nullable=False)
    rating_by_teacher = db.Column(db.Integer, default=0)
    rating_by_learner = db.Column(db.Integer, default=0)
    completed = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

    request = db.relationship('SynapseRequest',
                              backref=db.backref('session', uselist=False))
    teacher = db.relationship('User', foreign_keys=[teacher_id],
                              backref=db.backref('teaching_sessions', lazy=True))
    learner = db.relationship('User', foreign_keys=[learner_id],
                              backref=db.backref('learning_sessions', lazy=True))


class Connection(db.Model):
    __tablename__ = 'connections'

    id = db.Column(db.Integer, primary_key=True)
    user1_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user2_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    skill_domain = db.Column(db.String(50), nullable=False)
    strength = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user1 = db.relationship('User', foreign_keys=[user1_id])
    user2 = db.relationship('User', foreign_keys=[user2_id])
