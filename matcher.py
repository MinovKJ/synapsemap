"""
SynapseMap Matching Engine
--------------------------
Calculates compatibility between two users based on skill gaps.
The core formula:
    Match Score = Σ (Teacher's skill level) × (Learner's desire to learn)
Higher scores mean one person's strength fills the other's gap.
"""

from models import User, UserSkill, SKILL_DOMAINS


def calculate_match_score(user1, user2):
    """
    Calculate how well user1 and user2 can learn from each other.
    Returns a dict with compatibility %, teachable topics, and learnable topics.
    """
    score = 0
    max_possible = 0
    can_teach_you = []   # what user2 can teach user1
    you_can_teach = []   # what user1 can teach user2

    for domain in SKILL_DOMAINS:
        u1_skill = user1.get_skill_level(domain)
        u1_learn = user1.get_learning_priority(domain)
        u2_skill = user2.get_skill_level(domain)
        u2_learn = user2.get_learning_priority(domain)

        # user2 teaches user1: user2 has skill, user1 wants to learn
        if u1_learn > 0 and u2_skill > 0 and u2_skill > u1_skill:
            gap_score = u2_skill * u1_learn
            score += gap_score
            can_teach_you.append({
                'domain': domain,
                'teacher_level': u2_skill,
                'learner_level': u1_skill,
                'value': gap_score
            })

        # user1 teaches user2: user1 has skill, user2 wants to learn
        if u2_learn > 0 and u1_skill > 0 and u1_skill > u2_skill:
            gap_score = u1_skill * u2_learn
            score += gap_score
            you_can_teach.append({
                'domain': domain,
                'teacher_level': u1_skill,
                'learner_level': u2_skill,
                'value': gap_score
            })

        # Max possible: 5 * 5 per direction per domain
        max_possible += 50  # 25 per direction × 2

    compatibility = round((score / max_possible) * 100) if max_possible > 0 else 0
    # Cap at 100
    compatibility = min(compatibility, 100)

    return {
        'score': score,
        'compatibility': compatibility,
        'can_teach_you': sorted(can_teach_you, key=lambda x: x['value'], reverse=True),
        'you_can_teach': sorted(you_can_teach, key=lambda x: x['value'], reverse=True)
    }


def get_top_matches(user, limit=12):
    """Get top N matches for a user, sorted by compatibility."""
    all_users = User.query.filter(User.id != user.id).all()
    matches = []

    for other in all_users:
        result = calculate_match_score(user, other)
        if result['compatibility'] > 0 and (result['can_teach_you'] or result['you_can_teach']):
            matches.append({
                'user': other,
                'score': result['score'],
                'compatibility': result['compatibility'],
                'can_teach_you': result['can_teach_you'][:3],
                'you_can_teach': result['you_can_teach'][:3]
            })

    matches.sort(key=lambda x: x['compatibility'], reverse=True)
    return matches[:limit]
