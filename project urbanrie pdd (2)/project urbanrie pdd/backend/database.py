import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

configured_database_url = os.getenv("DATABASE_URL")
if configured_database_url:
    database_url = make_url(configured_database_url)
else:
    database_url = URL.create(
        "sqlite",
        database=str(Path(__file__).resolve().with_name("urbanrise.db")),
    )

SQLALCHEMY_DATABASE_URL = database_url.render_as_string(hide_password=True)
connect_args = {"check_same_thread": False} if database_url.get_backend_name() == "sqlite" else {}
engine = create_engine(database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
