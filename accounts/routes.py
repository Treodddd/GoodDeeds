from urllib.parse import urlparse
from flask import render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from accounts import accounts
from accounts.forms import LoginForm, RegisterForm, ProfileForm
from accounts.services import get_user_stats, get_user_achievements
from extensions import db
from models import User, Participation, Initiative


def safe_next():
    target = request.form.get("next") or request.args.get("next") or ""
    parsed = urlparse(target)
    if target.startswith("/") and not target.startswith("//") and not parsed.netloc and not parsed.scheme:
        return target
    return ""


@accounts.route("/login/", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(safe_next() or url_for("core.home"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user and user.is_active and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash(f"Раді бачити вас, {user.first_name}!", "success")
            if request.is_json:
                return jsonify({"message": "Успішний вхід", "user": user.to_dict()})
            return redirect(safe_next() or url_for("core.home"))
        flash("Невірна пошта або пароль", "danger")
    if request.is_json and form.errors:
        return jsonify({"errors": form.errors}), 400
    return render_template("accounts/login.html", form=form, next=safe_next())


@accounts.route("/register/", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(safe_next() or url_for("core.home"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User.create_user(
            email=form.email.data,
            password=form.password.data,
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip()
        )
        login_user(user)
        flash("Профіль створено. Ласкаво просимо до GoodDeeds!", "success")
        if request.is_json:
            return jsonify({"message": "Профіль створено", "user": user.to_dict()}), 201
        return redirect(safe_next() or url_for("initiatives.list_initiatives_view"))
    if request.is_json and form.errors:
        return jsonify({"errors": form.errors}), 400
    return render_template("accounts/register.html", form=form, next=safe_next())


@accounts.route("/logout/", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Ви вийшли з акаунта", "info")
    if request.is_json:
        return jsonify({"message": "Ви вийшли з акаунта"})
    return redirect(url_for("core.home"))


@accounts.route("/profile/", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data.strip()
        current_user.last_name = form.last_name.data.strip()
        current_user.city = (form.city.data or "").strip()
        current_user.bio = (form.bio.data or "").strip()
        current_user.avatar_color = (form.avatar_color.data or "#5b21b6").strip()
        db.session.commit()
        flash("Профіль оновлено", "success")
        return redirect(url_for("accounts.profile"))
    participations = (
        Participation.query.filter_by(user_id=current_user.id, status="active")
        .join(Initiative).order_by(Initiative.event_date.desc()).all()
    )
    created = Initiative.query.filter_by(creator_id=current_user.id).order_by(Initiative.created_at.desc()).all()
    context = {
        "form": form,
        "participations": participations,
        "created": created,
        "stats": get_user_stats(current_user),
        "achievements": get_user_achievements(current_user),
    }
    if request.is_json:
        return jsonify({
            "user": current_user.to_dict(),
            "participations": [p.to_dict() for p in participations],
            "created": [i.to_dict(False) for i in created],
            "stats": context["stats"],
            "achievements": context["achievements"],
        })
    return render_template("accounts/profile.html", **context)
