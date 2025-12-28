# This file sets up the database connection
# Everything in the project depends on this file

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite database stored locally
# This is simple, fast, and perfect for A/B testing experiments
DATABASE_URL = "sqlite:///./ab_testing.db"

# Create the database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create a session factory
# Each request to the backend will use a session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all database models
Base = declarative_base()
