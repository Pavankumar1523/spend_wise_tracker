from datetime import date
from decimal import Decimal
from calendar import monthrange
from flask import request, render_template, flash, redirect, url_for
from sqlalchemy import func
from routes.common import main, valid_month, parse_amount
from models import db, Category, Transaction, Budget

@main.route("/budgets", methods=["GET", "POST"])
def budgets():
    try:
        month = valid_month(request.values.get("month", date.today().strftime("%Y-%m")))
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("main.budgets"))
    if request.method == "POST":
        try:
            category_id = request.form.get("category", type=int)
            if not db.session.get(Category, category_id):
                raise ValueError("Choose an existing category.")
            limit = parse_amount(request.form.get("limit"))
            item = Budget.query.filter_by(month=month, category_id=category_id).first()
            if item:
                item.limit = limit
            else:
                db.session.add(Budget(month=month, category_id=category_id, limit=limit))
            db.session.commit()
            flash("Budget saved.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("main.budgets", month=month))
    first = date.fromisoformat(month + "-01")
    last = first.replace(day=monthrange(first.year, first.month)[1])
    spending = {r[0]: r[2] for r in db.session.query(Category.id, Category.name, func.sum(Transaction.amount)).join(
        Transaction, Transaction.category_id == Category.id).filter(Transaction.kind == "expense",
        Transaction.date.between(first, last)).group_by(Category.id).all()}
    rows = []
    for item in Budget.query.filter_by(month=month).all():
        used = spending.get(item.category_id, Decimal(0))
        rows.append(dict(item=item, used=used, remaining=item.limit-used, percent=float(used/item.limit*100)))
    return render_template("budgets.html", rows=rows, month=month, categories=Category.query.order_by(Category.name).all(), page="budgets")

@main.post("/budgets/<int:ident>/delete")
def delete_budget(ident):
    item = db.get_or_404(Budget, ident)
    month = item.month
    db.session.delete(item)
    db.session.commit()
    flash("Budget deleted.", "success")
    return redirect(url_for("main.budgets", month=month))

