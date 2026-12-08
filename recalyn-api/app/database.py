import os
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

raw_url = os.getenv("DATABASE_URL", "").strip()
if raw_url.startswith("psql "):
    raw_url = raw_url[5:].strip()
raw_url = raw_url.strip("'\"")

if not raw_url:
    default_sqlite = "sqlite:////tmp/recalyn.db" if os.getenv("VERCEL") else "sqlite:///./recalyn.db"
    DATABASE_URL = default_sqlite
else:
    if raw_url.startswith("postgres://"):
        raw_url = "postgresql+psycopg://" + raw_url[len("postgres://"):]
    elif raw_url.startswith("postgresql://"):
        raw_url = "postgresql+psycopg://" + raw_url[len("postgresql://"):]
    elif raw_url.startswith("postgresql+psycopg2://"):
        raw_url = "postgresql+psycopg://" + raw_url[len("postgresql+psycopg2://"):]

    parts = urlsplit(raw_url)
    filtered_query = [(k, v) for k, v in parse_qsl(parts.query) if k != "channel_binding"]
    DATABASE_URL = urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(filtered_query), parts.fragment))

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
