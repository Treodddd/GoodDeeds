from flask import redirect, request, url_for
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user
from wtforms import PasswordField
from models import User, Category, Initiative, Participation
from extensions import db


class SecureModelView(ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.is_superuser

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("accounts.login", next=request.url))


class UserAdmin(SecureModelView):
    column_list = ("email", "first_name", "last_name", "city", "is_active", "is_staff", "is_superuser")
    column_searchable_list = ("email", "first_name", "last_name")
    column_exclude_list = ("password_hash",)
    form_excluded_columns = ("password_hash", "created_initiatives", "participations", "created_at")
    form_extra_fields = {"new_password": PasswordField("Новий пароль")}

    def on_model_change(self, form, model, is_created):
        password = form.new_password.data
        if password:
            model.set_password(password)


class InitiativeAdmin(SecureModelView):
    column_list = ("title", "city", "category", "creator", "event_date", "status")
    column_searchable_list = ("title", "city")
    column_filters = ("status", "city", "category")


def init_admin(app):
    admin = Admin(app, name="GoodDeeds", url="/admin")
    admin.add_view(UserAdmin(User, db.session, name="Користувачі"))
    admin.add_view(SecureModelView(Category, db.session, name="Категорії"))
    admin.add_view(InitiativeAdmin(Initiative, db.session, name="Ініціативи"))
    admin.add_view(SecureModelView(Participation, db.session, name="Участі"))
    return admin
