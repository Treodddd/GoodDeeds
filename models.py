from datetime import datetime
from flask_login import UserMixin
from sqlalchemy import CheckConstraint, UniqueConstraint
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(60), nullable=False)
    last_name = db.Column(db.String(60), nullable=False)
    city = db.Column(db.String(80), nullable=False, default="Львів")
    bio = db.Column(db.String(300), nullable=False, default="")
    avatar_color = db.Column(db.String(7), nullable=False, default="#5b21b6")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    is_staff = db.Column(db.Boolean, nullable=False, default=False)
    is_superuser = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    created_initiatives = db.relationship(
        "Initiative", back_populates="creator", lazy="select"
    )
    participations = db.relationship(
        "Participation", back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def initials(self):
        return f"{self.first_name[:1]}{self.last_name[:1]}".upper()

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return bool(self.password_hash) and check_password_hash(self.password_hash, password)

    @classmethod
    def create_user(cls, email, password=None, **extra):
        if not email:
            raise ValueError("Email обов'язковий")
        if not password:
            raise ValueError("Пароль обов'язковий")
        user = cls(email=email.strip().lower(), **extra)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    @classmethod
    def create_superuser(cls, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return cls.create_user(email, password, **extra)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "city": self.city,
            "bio": self.bio,
            "avatar_color": self.avatar_color,
            "initials": self.initials,
        }


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.String(300), nullable=False, default="")
    icon = db.Column(db.String(60), nullable=False, default="heart")
    initiatives = db.relationship("Initiative", back_populates="category")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "slug": self.slug,
                "description": self.description, "icon": self.icon}


class Initiative(db.Model):
    __tablename__ = "initiatives"
    __table_args__ = (
        CheckConstraint("volunteers_needed >= 1", name="ck_initiative_volunteers_positive"),
        CheckConstraint("status IN ('published', 'draft', 'completed', 'cancelled')",
                        name="ck_initiative_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    short_description = db.Column(db.String(240), nullable=False)
    description = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(80), nullable=False, default="Львів")
    location = db.Column(db.String(200), nullable=False)
    event_date = db.Column(db.DateTime, nullable=False)
    volunteers_needed = db.Column(db.Integer, nullable=False, default=1)
    image = db.Column(db.String(255), nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default="published", index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    creator_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)

    creator = db.relationship("User", back_populates="created_initiatives")
    category = db.relationship("Category", back_populates="initiatives")
    participations = db.relationship(
        "Participation", back_populates="initiative", cascade="all, delete-orphan"
    )

    @property
    def participants_count(self):
        return sum(1 for item in self.participations if item.status == "active")

    @property
    def progress(self):
        if not self.volunteers_needed:
            return 0
        return min(100, round(self.participants_count / self.volunteers_needed * 100))

    @property
    def is_full(self):
        return self.participants_count >= self.volunteers_needed

    def to_dict(self, include_description=True):
        data = {
            "id": self.id,
            "title": self.title,
            "short_description": self.short_description,
            "city": self.city,
            "location": self.location,
            "event_date": self.event_date.isoformat(),
            "volunteers_needed": self.volunteers_needed,
            "participants_count": self.participants_count,
            "progress": self.progress,
            "is_full": self.is_full,
            "image": self.image,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "creator": self.creator.to_dict() if self.creator else None,
            "category": self.category.to_dict() if self.category else None,
        }
        if include_description:
            data["description"] = self.description
        return data


class Participation(db.Model):
    __tablename__ = "participations"
    __table_args__ = (
        UniqueConstraint("user_id", "initiative_id", name="uq_user_initiative"),
        CheckConstraint("status IN ('active', 'cancelled')", name="ck_participation_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    initiative_id = db.Column(db.Integer, db.ForeignKey("initiatives.id", ondelete="CASCADE"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="active")
    joined_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    cancelled_at = db.Column(db.DateTime)

    user = db.relationship("User", back_populates="participations")
    initiative = db.relationship("Initiative", back_populates="participations")

    def to_dict(self):
        return {
            "id": self.id,
            "status": self.status,
            "joined_at": self.joined_at.isoformat(),
            "initiative": self.initiative.to_dict(False) if self.initiative else None,
        }
