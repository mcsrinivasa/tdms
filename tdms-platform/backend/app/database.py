from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# =====================================================
# Database URL
# =====================================================

# Default: Postgres in Docker
#DB_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://tdms_user:tdms_pass@postgres:5432/tdms_db")
DB_URL = os.getenv("DATABASE_URL", "sqlite:///./tdms.db")
engine = create_engine(DB_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# =====================================================
# Dependency for FastAPI routes
# =====================================================

def get_db():
    """FastAPI dependency for DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
