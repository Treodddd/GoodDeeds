import json
import secrets
from datetime import datetime
from pathlib import Path

from app import create_app
from extensions import db
from models import Category, Initiative, Participation, User

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "initiatives_seed.json"

CATEGORIES = {
    "Тварини": ("tvaryny", "paw-print", "Допомога тваринам і притулкам"),
    "Екологія": ("ekolohiya", "leaf", "Довкілля, озеленення та чисті простори"),
    "Освіта": ("osvita", "book-open", "Освітні та книжкові ініціативи"),
    "Допомога людям": ("dopomoha-lyudyam", "heart-handshake", "Підтримка людей і родин"),
    "Підтримка військових": ("pidtrymka-viyskovykh", "hand-heart", "Ініціативи підтримки українських військових"),
}

VOLUNTEERS = [
    ("Анна", "Коваль"), ("Олександр", "Мельник"), ("Софія", "Шевченко"),
    ("Максим", "Бондаренко"), ("Марія", "Ткаченко"), ("Артем", "Кравченко"),
    ("Дарина", "Олійник"), ("Дмитро", "Поліщук"), ("Ірина", "Лисенко"),
    ("Богдан", "Савчук"), ("Катерина", "Мороз"), ("Андрій", "Петренко"),
    ("Вікторія", "Ковальчук"), ("Роман", "Шевчук"), ("Юлія", "Мельничук"),
    ("Назар", "Гриценко"), ("Олена", "Романюк"), ("Тарас", "Климчук"),
    ("Анастасія", "Бойко"), ("Іван", "Марчук"), ("Поліна", "Сидоренко"),
    ("Михайло", "Захарчук"), ("Єва", "Кузьменко"), ("Денис", "Левченко"),
    ("Соломія", "Данилюк"), ("Владислав", "Кириленко"), ("Оксана", "Гаврилюк"),
    ("Павло", "Костенко"), ("Аліна", "Павленко"), ("Василь", "Остапчук"),
    ("Наталія", "Білик"), ("Кирило", "Дорошенко"), ("Лілія", "Яремчук"),
    ("Єгор", "Тимошенко"), ("Марта", "Федорів"),
]


def get_or_create_category(name):
    slug, icon, description = CATEGORIES[name]
    category = Category.query.filter_by(slug=slug).first()
    if not category:
        category = Category(name=name, slug=slug, icon=icon, description=description)
        db.session.add(category)
    else:
        category.name = name
        category.icon = icon
        category.description = description
    return category


def get_creator():
    creator = User.query.filter_by(is_superuser=True).first() or User.query.first()
    if creator:
        return creator
    creator = User(
        email="demo.organizer@gooddeeds.local",
        first_name="Команда",
        last_name="GoodDeeds",
        city="Львів",
        bio="Демонстраційний організатор ініціатив GoodDeeds",
    )
    creator.set_password(secrets.token_urlsafe(24))
    db.session.add(creator)
    db.session.flush()
    return creator


def get_demo_volunteers():
    volunteers = []
    for index, (first_name, last_name) in enumerate(VOLUNTEERS, start=1):
        email = f"demo.volunteer.{index:02d}@gooddeeds.local"
        volunteer = User.query.filter_by(email=email).first()
        if not volunteer:
            volunteer = User(
                email=email,
                first_name=first_name,
                last_name=last_name,
                city="Львів",
                bio="Демонстраційний профіль волонтера GoodDeeds",
            )
            volunteer.set_password(secrets.token_urlsafe(24))
            db.session.add(volunteer)
        volunteers.append(volunteer)
    db.session.flush()
    return volunteers


def seed():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        records = json.load(file)

    categories = {name: get_or_create_category(name) for name in CATEGORIES}
    creator = get_creator()
    volunteers = get_demo_volunteers()
    db.session.flush()

    for record in records:
        initiative = Initiative.query.filter_by(title=record["title"]).first()
        if not initiative:
            initiative = Initiative(title=record["title"], creator_id=creator.id)
            db.session.add(initiative)

        initiative.short_description = record["short_description"]
        initiative.description = record["description"]
        initiative.city = record["city"]
        initiative.location = record["location"]
        initiative.event_date = datetime.fromisoformat(record["event_date"])
        initiative.volunteers_needed = record["goal"]
        initiative.image = record["image"]
        initiative.status = "published"
        initiative.category = categories[record["category"]]
        initiative.creator_id = creator.id
        db.session.flush()

        active_count = Participation.query.filter_by(
            initiative_id=initiative.id,
            status="active",
        ).count()
        missing_count = max(0, record["joined"] - active_count)
        existing_ids = {
            item.user_id for item in Participation.query.filter_by(
                initiative_id=initiative.id,
            ).all()
        }
        added = 0
        for volunteer in volunteers:
            if added >= missing_count:
                break
            if volunteer.id in existing_ids or volunteer.id == creator.id:
                continue
            db.session.add(Participation(user_id=volunteer.id, initiative_id=initiative.id))
            added += 1

    db.session.commit()
    print(f"Готово: опубліковано/оновлено {len(records)} ініціатив та {len(CATEGORIES)} категорій.")
    print("Демо-учасники створені з адресами @gooddeeds.local; їхні випадкові паролі не використовуються для входу.")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        seed()
