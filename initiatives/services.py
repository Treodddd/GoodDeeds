from datetime import datetime
from sqlalchemy import or_
from extensions import db
from models import Initiative, Participation, Category


def list_initiatives(search=None, category_id=None, city=None, sort="newest", page=1, per_page=9):
    query = Initiative.query.filter_by(status="published")
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(Initiative.title.ilike(term),
                                 Initiative.short_description.ilike(term),
                                 Initiative.description.ilike(term)))
    if category_id:
        query = query.filter_by(category_id=category_id)
    if city:
        query = query.filter(Initiative.city.ilike(f"%{city.strip()}%"))
    if sort == "oldest":
        query = query.order_by(Initiative.event_date.asc())
    elif sort == "soonest":
        query = query.order_by(Initiative.event_date.asc())
    else:
        query = query.order_by(Initiative.created_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def join_initiative(user, initiative):
    if initiative.status != "published":
        raise ValueError("Ця ініціатива недоступна")
    if initiative.creator_id == user.id:
        raise ValueError("Не можна долучитися до власної ініціативи")
    participation = Participation.query.filter_by(
        user_id=user.id, initiative_id=initiative.id
    ).first()
    if participation and participation.status == "active":
        raise ValueError("Ви вже долучилися до цієї ініціативи")
    if initiative.is_full:
        raise ValueError("На цю ініціативу вже набрано необхідну кількість волонтерів")
    if participation:
        participation.status = "active"
        participation.cancelled_at = None
        participation.joined_at = datetime.utcnow()
    else:
        participation = Participation(user_id=user.id, initiative_id=initiative.id)
        db.session.add(participation)
    db.session.commit()
    return participation


def leave_initiative(user, initiative):
    participation = Participation.query.filter_by(
        user_id=user.id, initiative_id=initiative.id, status="active"
    ).first()
    if not participation:
        raise ValueError("Ви не зареєстровані на цю ініціативу")
    participation.status = "cancelled"
    participation.cancelled_at = datetime.utcnow()
    db.session.commit()
    return participation


def get_platform_stats():
    return {
        "initiatives": Initiative.query.filter_by(status="published").count(),
        "volunteers": db.session.query(Participation.user_id).filter_by(status="active").distinct().count(),
        "cities": db.session.query(Initiative.city).filter_by(status="published").distinct().count(),
        "participations": Participation.query.filter_by(status="active").count(),
    }


def get_homepage_data():
    categories = Category.query.order_by(Category.name).all()
    latest = Initiative.query.filter_by(status="published").order_by(Initiative.created_at.desc()).limit(6).all()
    popular = Initiative.query.filter_by(status="published").all()
    popular.sort(key=lambda item: (item.participants_count, item.created_at), reverse=True)
    return {
        "categories": categories,
        "latest_initiatives": latest,
        "popular_initiatives": popular[:3],
        "stats": get_platform_stats(),
    }
