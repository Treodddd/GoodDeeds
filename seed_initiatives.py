import json
from datetime import datetime
from pathlib import Path

from extensions import db
from models import Category, Initiative, Participation, User

# Замініть ім'я модуля/функції фабрики на ваш реальний entrypoint, якщо він відрізняється
try:
    from app import app
except ImportError:
    from wsgi import app  # або create_app()


CATEGORY_META = {
    "Тварини": ("tvaryny", "Допомога притулкам та безпритульним тваринам", "🐾"),
    "Екологія": ("ekolohiia", "Прибирання, озеленення та турбота про довкілля", "🌿"),
    "Освіта": ("osvita", "Книжки, навчання та розвиток дітей і молоді", "📚"),
    "Допомога людям": ("dopomoha-liudiam", "Підтримка родин, літніх людей та тих, хто у скруті", "🤝"),
    "Підтримка військових": ("pidtrymka-viiskovykh", "Підтримка захисників, шпиталів та реабілітації", "🛡️"),
}


def get_or_create_demo_users(count_needed: int) -> list[User]:
    users = list(User.query.order_by(User.id).all())
    if not users:
        organizer = User.create_user(
            email="coordinator@gooddeeds.local",
            password="ChangeMe123!",
            first_name="Олена",
            last_name="Коваль",
            city="Львів",
            bio="Координаторка волонтерських ініціатив",
            is_staff=True,
        )
        users.append(organizer)

    idx = len(users) + 1
    while len(users) < count_needed:
        email = f"volunteer{idx}@gooddeeds.local"
        existing = User.query.filter_by(email=email).first()
        if not existing:
            existing = User.create_user(
                email=email,
                password="ChangeMe123!",
                first_name=f"Волонтер",
                last_name=f"#{idx}",
                city="Львів",
            )
        users.append(existing)
        idx += 1

    return users


def get_or_create_category(name: str) -> Category:
    cat = Category.query.filter_by(name=name).first()
    if cat:
        return cat
    slug, desc, icon = CATEGORY_META.get(
        name,
        (name.lower().replace(" ", "-"), "", "heart"),
    )
    cat = Category(name=name, slug=slug, description=desc, icon=icon)
    db.session.add(cat)
    db.session.flush()
    return cat


def seed(json_path: str = "initiatives_seed.json") -> None:
    data = json.loads(Path(json_path).read_text(encoding="utf-8"))

    max_joined = max((int(item.get("joined", 0)) for item in data), default=0)
    users = get_or_create_demo_users(max(1, max_joined))
    default_creator = users[0]

    created_count = 0
    updated_count = 0

    for item in data:
        category = get_or_create_category(item["category"])
        event_dt = datetime.fromisoformat(item["event_date"])
        volunteers_needed = max(1, int(item.get("goal", 1)))
        joined_target = max(0, min(volunteers_needed, int(item.get("joined", 0))))
        image_path = item.get("image", "").strip()

        initiative = Initiative.query.filter_by(title=item["title"]).first()
        if not initiative:
            initiative = Initiative(
                title=item["title"],
                short_description=item["short_description"],
                description=item["description"],
                city=item["city"],
                location=item["location"],
                event_date=event_dt,
                volunteers_needed=volunteers_needed,
                image=image_path,
                status="published",
                creator_id=default_creator.id,
                category_id=category.id,
            )
            db.session.add(initiative)
            db.session.flush()
            created_count += 1
        else:
            initiative.short_description = item["short_description"]
            initiative.description = item["description"]
            initiative.city = item["city"]
            initiative.location = item["location"]
            initiative.event_date = event_dt
            initiative.volunteers_needed = volunteers_needed
            initiative.image = image_path
            initiative.category_id = category.id
            initiative.status = "published"
            updated_count += 1

        active_participations = [
            p for p in initiative.participations if p.status == "active"
        ]
        current_count = len(active_participations)

        if current_count < joined_target:
            existing_user_ids = {p.user_id for p in initiative.participations}
            for u in users:
                if current_count >= joined_target:
                    break
                if u.id in existing_user_ids:
                    continue
                db.session.add(
                    Participation(
                        user_id=u.id,
                        initiative_id=initiative.id,
                        status="active",
                    )
                )
                existing_user_ids.add(u.id)
                current_count += 1

    db.session.commit()
    print(f"Готово. Створено: {created_count}, оновлено: {updated_count}.")


if __name__ == "__main__":
    with app.app_context():
        seed()