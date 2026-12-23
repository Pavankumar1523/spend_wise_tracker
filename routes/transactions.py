from datetime import date
from flask import request, render_template, flash, redirect, url_for
from routes.common import main, parse_date, parse_amount
from models import db, Transaction, Category

@main.route("/transactions")
@main.route("/income", endpoint="income")
@main.route("/expenses", endpoint="expenses")
def transactions():
    endpoint = request.path.strip("/")
    kind = {"income": "income", "expenses": "expense"}.get(endpoint, "")
    if not kind:
        kind = request.args.get("kind", "")
    query = Transaction.query
    if kind in ("income", "expense"):
        query = query.filter_by(kind=kind)
    search = request.args.get("q", "").strip()
    if search:
        query = query.filter(Transaction.title.ilike("%" + search + "%"))
    try:
        category = request.args.get("category", type=int)
        if category:
            query = query.filter_by(category_id=category)
        if request.args.get("start"):
            query = query.filter(Transaction.date >= parse_date(request.args["start"]))
        if request.args.get("end"):
            query = query.filter(Transaction.date <= parse_date(request.args["end"]))
        for param, column, op in [("min", Transaction.amount, "min"), ("max", Transaction.amount, "max")]:
            if request.args.get(param):
                amount = parse_amount(request.args[param])
                query = query.filter(column >= amount if op == "min" else column <= amount)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(request.path)
    order = request.args.get("sort", "newest")
    ordering = {"newest": Transaction.date.desc(), "oldest": Transaction.date.asc(),
                "highest": Transaction.amount.desc(), "lowest": Transaction.amount.asc()}
    page_number = max(1, request.args.get("page", 1, type=int))
    results = query.order_by(ordering.get(order, Transaction.date.desc()), Transaction.id.desc()).paginate(
        page=page_number, per_page=12, error_out=False)
    return render_template("transactions.html", results=results, categories=Category.query.order_by(Category.name).all(),
                           kind=kind, page=endpoint, order=order, search=search)

@main.route("/transaction/new", methods=["GET", "POST"])
@main.route("/transaction/<int:ident>/edit", methods=["GET", "POST"])
def transaction_form(ident=None):
    item = db.get_or_404(Transaction, ident) if ident else None
    selected = item.kind if item else request.args.get("kind", "expense")
    if selected not in ("income", "expense"):
        selected = "expense"
    if request.method == "POST":
        try:
            kind = request.form.get("kind")
            title = request.form.get("title", "").strip()
            if kind not in ("income", "expense") or not 1 <= len(title) <= 120:
                raise ValueError("Choose a type and enter a title of up to 120 characters.")
            amount = parse_amount(request.form.get("amount"))
            day = parse_date(request.form.get("date"))
            category_id = request.form.get("category", type=int) if kind == "expense" else None
            if kind == "expense" and not db.session.get(Category, category_id):
                raise ValueError("Choose an existing expense category.")
            payment = request.form.get("payment", "").strip()[:40]
            description = request.form.get("description", "").strip()[:2000]
            if not item:
                item = Transaction()
                db.session.add(item)
            item.kind, item.title, item.amount, item.date = kind, title, amount, day
            item.category_id, item.payment, item.description = category_id, payment, description
            db.session.commit()
            flash("Transaction saved.", "success")
            return redirect(url_for("main.transactions", kind=kind))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("transaction_form.html", item=item, selected=selected,
                           categories=Category.query.order_by(Category.name).all(), today=date.today(), page="transactions")

@main.post("/transaction/<int:ident>/delete")
def delete_transaction(ident):
    item = db.get_or_404(Transaction, ident)
    db.session.delete(item)
    db.session.commit()
    flash("Transaction deleted.", "success")
    return redirect(url_for("main.transactions"))

