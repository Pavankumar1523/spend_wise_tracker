from datetime import date
from decimal import Decimal
import pytest
from app import create_app
from models import db, Category, Transaction, Budget

@pytest.fixture
def app(tmp_path):
    application = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (tmp_path / "test.db").as_posix()})
    yield application
    with application.app_context():
        db.session.remove()
        db.engine.dispose()

@pytest.fixture
def client(app):
    return app.test_client()

def test_pages(client):
    for path in ["/", "/transactions", "/income", "/expenses", "/transaction/new", "/categories", "/budgets", "/reports", "/profile"]:
        assert client.get(path).status_code == 200

def test_transaction_lifecycle(app, client):
    with app.app_context():
        category_id = Category.query.filter_by(name="Food").one().id
    day = date.today().isoformat()
    expense = {"kind":"expense", "title":"Lunch", "amount":"250.50", "date":day, "category":str(category_id), "payment":"UPI"}
    income = {"kind":"income", "title":"Salary", "amount":"5000", "date":day}
    assert client.post("/transaction/new", data=expense).status_code == 302
    assert client.post("/transaction/new", data=income).status_code == 302
    with app.app_context():
        expense_id = Transaction.query.filter_by(title="Lunch").one().id
        income_id = Transaction.query.filter_by(title="Salary").one().id
    assert b"4,749.50" in client.get("/").data
    expense["amount"] = "300"
    income["amount"] = "6000"
    assert client.post(f"/transaction/{expense_id}/edit", data=expense).status_code == 302
    assert client.post(f"/transaction/{income_id}/edit", data=income).status_code == 302
    assert b"5,700.00" in client.get("/").data
    assert client.post(f"/transaction/{expense_id}/delete").status_code == 302
    assert client.post(f"/transaction/{income_id}/delete").status_code == 302
    with app.app_context():
        assert Transaction.query.count() == 0

def test_budget_reports_and_categories(app, client):
    month = date.today().strftime("%Y-%m")
    client.post("/categories", data={"name":"Pets", "color":"#123456"})
    with app.app_context():
        cat = Category.query.filter_by(name="Pets").one().id
    client.post("/transaction/new", data={"kind":"expense", "title":"Vet", "amount":"85", "date":date.today().isoformat(), "category":str(cat)})
    client.post("/budgets", data={"month":month, "category":str(cat), "limit":"100"})
    assert b"Approaching budget limit" in client.get("/budgets?month="+month).data
    client.post("/budgets", data={"month":month, "category":str(cat), "limit":"70"})
    assert b"Budget exceeded" in client.get("/budgets?month="+month).data
    client.post(f"/categories/{cat}/delete", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Category, cat) is not None
        budget = Budget.query.filter_by(category_id=cat).one().id
    for period in ["daily", "weekly", "monthly", "yearly"]:
        assert b"Vet" not in client.get("/reports?period="+period).data
        assert client.get("/reports?period="+period).status_code == 200
    export = client.get("/reports/export")
    assert export.status_code == 200 and b"Vet" in export.data
    assert client.post(f"/budgets/{budget}/delete").status_code == 302

def test_validation_and_settings(client):
    response = client.post("/transaction/new", data={"kind":"expense","title":"Invalid","amount":"-1","date":"bad"}, follow_redirects=True)
    assert b"positive amount" in response.data
    client.post("/profile", data={"name":"Alex","currency":"USD"})
    assert b"Alex" in client.get("/profile").data

def test_persistence(tmp_path):
    config = {"TESTING":True, "SQLALCHEMY_DATABASE_URI":"sqlite:///" + (tmp_path / "persist.db").as_posix()}
    first = create_app(config)
    first.test_client().post("/transaction/new", data={"kind":"income","title":"Pay","amount":"123.45","date":date.today().isoformat()})
    with first.app_context():
        db.session.remove()
        db.engine.dispose()
    second = create_app(config)
    with second.app_context():
        assert Transaction.query.one().amount == Decimal("123.45")
        db.session.remove()
        db.engine.dispose()

