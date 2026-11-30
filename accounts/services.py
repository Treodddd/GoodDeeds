from models import User, Initiative, Participation
from extensions import db


def get_user_stats(user):
    active_participations = Participation.query.filter_by(user_id=user.id, status="active").count()
    created_count = Initiative.query.filter_by(creator_id=user.id).count()
    completed_participations = (
        Participation.query.join(Initiative)
        .filter(Participation.user_id == user.id,
                Participation.status == "active",
                Initiative.status == "completed").count()
    )
    return {
        "participations": active_participations,
        "created_initiatives": created_count,
        "completed_participations": completed_participations,
    }


def get_user_achievements(user):
    stats = get_user_stats(user)
    achievements = []
    if stats["participations"] >= 1:
        achievements.append({"code": "first_participation", "title": "Перша добра справа",
                             "description": "Долучилися до першої ініціативи"})
    if stats["participations"] >= 5:
        achievements.append({"code": "five_participations", "title": "Активний волонтер",
                             "description": "Долучилися до п'яти ініціатив"})
    if stats["created_initiatives"] >= 1:
        achievements.append({"code": "organizer", "title": "Організатор",
                             "description": "Створили власну ініціативу"})
    return achievements
