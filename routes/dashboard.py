from flask import render_template, flash, redirect, url_for
from routes.common import main, date_range, summary, monthly_series, chart_data
from models import Transaction

@main.app_errorhandler(404)
def missing(error):
    return render_template("error.html", message="That page or record could not be found."), 404

@main.route("/")
def dashboard():
    try:
        start, end = date_range()
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("main.dashboard"))
    recent = Transaction.query.filter(Transaction.date.between(start, end)).order_by(Transaction.date.desc(), Transaction.id.desc()).limit(6).all()
    return render_template("dashboard.html", stats=summary(start, end), balance=summary()["savings"], start=start, end=end,
                           recent=recent, breakdown=chart_data(start, end), series=monthly_series(end),
                           page="dashboard")

