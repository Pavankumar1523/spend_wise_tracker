from flask import request, render_template, flash, redirect, url_for
from routes.common import main
from models import db, Preference

@main.route("/profile", methods=["GET", "POST"])
def profile():
    preference = db.session.get(Preference, 1)
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        currency = request.form.get("currency", "")
        if not 1 <= len(name) <= 100 or currency not in ("INR", "USD", "EUR", "GBP"):
            flash("Enter a name and choose a supported currency.", "error")
        else:
            preference.name, preference.currency = name, currency
            db.session.commit()
            flash("Settings saved.", "success")
            return redirect(url_for("main.profile"))
    return render_template("profile.html", page="profile")

