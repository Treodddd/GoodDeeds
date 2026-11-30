import os
import uuid
from pathlib import Path
from flask import render_template, redirect, url_for, request, flash, jsonify, current_app, abort
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from initiatives import initiatives
from initiatives.forms import InitiativeForm
from initiatives.services import list_initiatives, join_initiative, leave_initiative
from extensions import db
from models import Initiative, Category


def save_image(file):
    if not file or not file.filename:
        return ""
    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if extension not in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]:
        raise ValueError("Дозволені формати зображень: JPG, JPEG, PNG, WEBP")
    folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.{extension}"
    file.save(os.path.join(folder, secure_filename(filename)))
    return f"initiatives/{filename}"


@initiatives.route("/", methods=["GET"])
def list_initiatives_view():
    page = request.args.get("page", 1, type=int)
    pagination = list_initiatives(
        search=request.args.get("q"),
        category_id=request.args.get("category", type=int),
        city=request.args.get("city"),
        sort=request.args.get("sort", "newest"),
        page=max(page, 1),
    )
    categories = Category.query.order_by(Category.name).all()
    if request.is_json:
        return jsonify({
            "items": [item.to_dict(False) for item in pagination.items],
            "page": pagination.page,
            "pages": pagination.pages,
            "total": pagination.total,
        })
    selected_category = request.args.get("category", type=int)
    return render_template(
        "initiatives/list.html",
        pagination=pagination,
        categories=categories,
        selected_category=selected_category,
    )

@initiatives.route("/<int:initiative_id>/", methods=["GET"])
def detail(initiative_id):
    initiative = Initiative.query.get_or_404(initiative_id)
    if initiative.status != "published" and (
        not current_user.is_authenticated or
        (current_user.id != initiative.creator_id and not current_user.is_superuser)
    ):
        abort(404)
    if request.is_json:
        return jsonify(initiative.to_dict())
    return render_template("initiatives/detail.html", initiative=initiative)


@initiatives.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    form = InitiativeForm()
    form.set_categories()
    if form.validate_on_submit():
        try:
            image_path = save_image(form.image.data)
        except ValueError as error:
            flash(str(error), "danger")
            return render_template("initiatives/create.html", form=form)
        initiative = Initiative(
            title=form.title.data.strip(),
            short_description=form.short_description.data.strip(),
            description=form.description.data.strip(),
            category_id=form.category_id.data,
            city=form.city.data.strip(),
            location=form.location.data.strip(),
            event_date=form.event_date.data,
            volunteers_needed=form.volunteers_needed.data,
            image=image_path,
            creator_id=current_user.id,
        )
        db.session.add(initiative)
        db.session.commit()
        flash("Ініціативу успішно створено", "success")
        return redirect(url_for("initiatives.detail", initiative_id=initiative.id))
    return render_template("initiatives/create.html", form=form)


@initiatives.route("/<int:initiative_id>/edit/", methods=["GET", "POST"])
@login_required
def edit(initiative_id):
    initiative = Initiative.query.get_or_404(initiative_id)
    if initiative.creator_id != current_user.id and not current_user.is_superuser:
        abort(403)
    form = InitiativeForm(obj=initiative)
    form.set_categories()
    if form.validate_on_submit():
        initiative.title = form.title.data.strip()
        initiative.short_description = form.short_description.data.strip()
        initiative.description = form.description.data.strip()
        initiative.category_id = form.category_id.data
        initiative.city = form.city.data.strip()
        initiative.location = form.location.data.strip()
        initiative.event_date = form.event_date.data
        initiative.volunteers_needed = form.volunteers_needed.data
        if form.image.data:
            try:
                initiative.image = save_image(form.image.data)
            except ValueError as error:
                flash(str(error), "danger")
                return render_template("initiatives/create.html", form=form, initiative=initiative)
        db.session.commit()
        flash("Ініціативу оновлено", "success")
        return redirect(url_for("initiatives.detail", initiative_id=initiative.id))
    return render_template("initiatives/create.html", form=form, initiative=initiative)


@initiatives.route("/<int:initiative_id>/delete/", methods=["POST"])
@login_required
def delete(initiative_id):
    initiative = Initiative.query.get_or_404(initiative_id)
    if initiative.creator_id != current_user.id and not current_user.is_superuser:
        abort(403)
    db.session.delete(initiative)
    db.session.commit()
    flash("Ініціативу видалено", "info")
    return redirect(url_for("initiatives.list_initiatives_view"))

@initiatives.route("/<int:initiative_id>/join/", methods=["POST"])
@login_required
def join(initiative_id):
    initiative = Initiative.query.get_or_404(initiative_id)
    try:
        join_initiative(current_user, initiative)
    except ValueError as error:
        if request.is_json:
            return jsonify({"error": str(error)}), 400
        flash(str(error), "warning")
    else:
        if request.is_json:
            return jsonify({"message": "Ви долучилися", "initiative": initiative.to_dict(False)})
        flash("Ви успішно долучилися до ініціативи", "success")
    return redirect(url_for("initiatives.detail", initiative_id=initiative.id))


@initiatives.route("/<int:initiative_id>/leave/", methods=["POST"])
@login_required
def leave(initiative_id):
    initiative = Initiative.query.get_or_404(initiative_id)
    try:
        leave_initiative(current_user, initiative)
    except ValueError as error:
        if request.is_json:
            return jsonify({"error": str(error)}), 400
        flash(str(error), "warning")
    else:
        if request.is_json:
            return jsonify({"message": "Участь скасовано"})
        flash("Участь скасовано", "info")
    return redirect(url_for("initiatives.detail", initiative_id=initiative.id))
