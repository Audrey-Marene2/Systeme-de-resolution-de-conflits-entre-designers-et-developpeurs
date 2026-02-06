# database.py charge .env, crée l’engine SQLAlchemy et la factory SessionLocal. get_db() sera utilisé par FastAPI.
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# charger .env local
env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(env_path)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL non trouvé dans .env (core_service/.env)")

# engine SQLAlchemy (future=True recommended pour SQLAlchemy 2.x)
engine = create_engine(DATABASE_URL, echo=False, future=True)

# Session factory
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

# Base pour modèles
Base = declarative_base()

# Dépendance FastAPI pour récupérer la session DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
