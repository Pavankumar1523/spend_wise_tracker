from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + (BASE_DIR / "instance" / "spendwise.db").as_posix()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "local-development-notifications"

