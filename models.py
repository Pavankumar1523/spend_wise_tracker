from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def timestamp():
    return datetime.now(timezone.utc)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    color = db.Column(db.String(7), nullable=False, default="#729488")
    created_at = db.Column(db.DateTime(timezone=True), default=timestamp)
    transactions = db.relationship("Transaction", back_populates="category")
    budgets = db.relationship("Budget", back_populates="category")

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(10), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=True)
    payment = db.Column(db.String(40), default="")
    description = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime(timezone=True), default=timestamp)
    updated_at = db.Column(db.DateTime(timezone=True), default=timestamp, onupdate=timestamp)
    category = db.relationship("Category", back_populates="transactions")

class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.String(7), nullable=False)
    limit = db.Column(db.Numeric(14, 2), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=timestamp)
    category = db.relationship("Category", back_populates="budgets")
    __table_args__ = (db.UniqueConstraint("month", "category_id"),)

class Preference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, default="My workspace")
    currency = db.Column(db.String(3), nullable=False, default="INR")

