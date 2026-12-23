from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from calendar import monthrange
import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, Response
from sqlalchemy import func
from models import db, Transaction, Category, Budget, Preference

main = Blueprint("main", __name__)

def parse_date(value):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        raise ValueError("Choose a valid date.")

def parse_amount(value):
    try:
        amount = Decimal(value)
        if not amount.is_finite() or amount <= 0 or amount > Decimal("999999999999.99") or amount.as_tuple().exponent < -2:
            raise ValueError
        return amount
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Enter a positive amount with at most two decimal places.")

def valid_month(value):
    try:
        parsed = date.fromisoformat(value + "-01")
        return parsed.strftime("%Y-%m")
    except (ValueError, TypeError):
        raise ValueError("Choose a valid month.")

def total(query):
    return db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(*query).scalar()

def summary(start=None, end=None):
    filters = []
    if start:
        filters.append(Transaction.date >= start)
    if end:
        filters.append(Transaction.date <= end)
    income = total(filters + [Transaction.kind == "income"])
    expense = total(filters + [Transaction.kind == "expense"])
    return dict(income=income, expense=expense, savings=income-expense)

def category_totals(start, end):
    return db.session.query(Category.name, Category.color, func.sum(Transaction.amount)).join(
        Transaction, Transaction.category_id == Category.id
    ).filter(Transaction.kind == "expense", Transaction.date >= start, Transaction.date <= end).group_by(
        Category.id
    ).order_by(func.sum(Transaction.amount).desc()).all()

def chart_data(start, end):
    rows = category_totals(start, end)
    return dict(categories=[r[0] for r in rows], colors=[r[1] for r in rows],
                amounts=[float(r[2]) for r in rows])

def monthly_series(end):
    months = []
    cursor = end.replace(day=1)
    for _ in range(6):
        last = cursor.replace(day=monthrange(cursor.year, cursor.month)[1])
        stats = summary(cursor, last)
        months.append((cursor.strftime("%b %Y"), float(stats["income"]), float(stats["expense"])))
        cursor = (cursor - timedelta(days=1)).replace(day=1)
    return list(reversed(months))

def date_range():
    today = date.today()
    start = parse_date(request.args.get("start") or today.replace(day=1).isoformat())
    end = parse_date(request.args.get("end") or today.isoformat())
    if start > end:
        raise ValueError("Start date must be before the end date.")
    return start, end

