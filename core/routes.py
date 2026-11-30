from flask import render_template, jsonify
from core import core
from core.services import get_home_data


@core.route("/")
def home():
    data = get_home_data()
    if __import__("flask").request.is_json:
        return jsonify({
            "categories": [item.to_dict() for item in data["categories"]],
            "latest_initiatives": [item.to_dict(False) for item in data["latest_initiatives"]],
            "popular_initiatives": [item.to_dict(False) for item in data["popular_initiatives"]],
            "stats": data["stats"],
        })
    return render_template("core/home.html", **data)


@core.route("/about/")
def about():
    return render_template("core/about.html")
