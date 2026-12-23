from datetime import timedelta
from decimal import Decimal
import csv
import io
from flask import request, render_template, flash, redirect, url_for, Response
from routes.common import main, date_range, summary, chart_data
from models import Transaction

@main.route("/reports")
def reports():
    try:
        start, end = date_range()
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("main.reports"))
    period = request.args.get("period", "monthly")
    if period not in ("daily", "weekly", "monthly", "yearly"):
        period = "monthly"
    groups = {}
    for item in Transaction.query.filter(Transaction.date.between(start, end)).order_by(Transaction.date).all():
        day = item.date
        key = {"daily": day.isoformat(), "weekly": (day-timedelta(days=day.weekday())).isoformat(),
               "monthly": day.strftime("%Y-%m"), "yearly": day.strftime("%Y")}[period]
        row = groups.setdefault(key, dict(income=Decimal(0), expense=Decimal(0)))
        row[item.kind] += item.amount
    return render_template("reports.html", stats=summary(start, end), start=start, end=end, period=period,
                           groups=groups, breakdown=chart_data(start, end), page="reports")

@main.route("/reports/export")
def export():
    try:
        start, end = date_range()
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("main.reports"))
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["Date", "Type", "Title", "Category", "Amount", "Payment", "Description"])
    for item in Transaction.query.filter(Transaction.date.between(start, end)).order_by(Transaction.date).all():
        writer.writerow([item.date, item.kind, item.title, item.category.name if item.category else "",
                         item.amount, item.payment, item.description])
    return Response(stream.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=spendwise-report.csv"})

