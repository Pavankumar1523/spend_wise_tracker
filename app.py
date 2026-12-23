from pathlib import Path
from flask import Flask, request, url_for
from config import Config
from models import db, Category, Preference

DEFAULT_CATEGORIES = [
    ("Food", "#27866d"), ("Transportation", "#5a83c5"), ("Shopping", "#b384c7"),
    ("Education", "#d39a44"), ("Entertainment", "#dc806d"), ("Healthcare", "#6daab0"),
    ("Bills", "#8c91b8"), ("Rent", "#b39a79"), ("Travel", "#74a775"), ("Others", "#89939f")
]

def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    from routes.main import main
    app.register_blueprint(main)
    with app.app_context():
        db.create_all()
        if not db.session.get(Preference, 1):
            db.session.add(Preference(id=1))
            for name, color in DEFAULT_CATEGORIES:
                db.session.add(Category(name=name, color=color))
        db.session.commit()

    @app.context_processor
    def workspace():
        preference = db.session.get(Preference, 1)
        return dict(preference=preference)

    @app.context_processor
    def pagination_helpers():
        def page_url(number):
            args = request.args.to_dict()
            args["page"] = number
            return url_for(request.endpoint, **args)
        return dict(page_url=page_url)

    @app.template_filter("money")
    def money(value):
        return f"{float(value or 0):,.2f}"

    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)

