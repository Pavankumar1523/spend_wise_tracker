import re
from flask import request, render_template, flash, redirect, url_for
from sqlalchemy import func
from routes.common import main
from models import db, Category

@main.route("/categories", methods=["GET", "POST"])
def categories():
    if request.method == "POST":
        try:
            ident = request.form.get("id", type=int)
            item = db.get_or_404(Category, ident) if ident else Category()
            name = request.form.get("name", "").strip()
            color = request.form.get("color", "#27866d")
            if not 1 <= len(name) <= 80 or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
                raise ValueError("Enter a category name and valid color.")
            duplicate = Category.query.filter(func.lower(Category.name) == name.lower()).first()
            if duplicate and duplicate.id != ident:
                raise ValueError("A category with that name already exists.")
            item.name, item.color = name, color
            if not ident:
                db.session.add(item)
            db.session.commit()
            flash("Category saved.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("main.categories"))
    return render_template("categories.html", categories=Category.query.order_by(Category.name).all(), page="categories")

@main.post("/categories/<int:ident>/delete")
def delete_category(ident):
    item = db.get_or_404(Category, ident)
    if item.transactions or item.budgets:
        flash("This category is in use. Reassign its transactions or remove its budgets first.", "error")
    else:
        db.session.delete(item)
        db.session.commit()
        flash("Category deleted.", "success")
    return redirect(url_for("main.categories"))

