# This file defines the database tables
# Each table represents a real world concept

from sqlalchemy import Column, Integer, String
from backend.database import Base

class Headline(Base):
    """
    This table stores each headline variant
    and its performance metrics.
    """

    __tablename__ = "headlines"

    # Unique identifier for each headline
    id = Column(Integer, primary_key=True, index=True)

    # The actual headline text shown to users
    text = Column(String, nullable=False)

    # Number of times this headline was shown
    impressions = Column(Integer, default=0)

    # Number of users who clicked 'Accept'
    accepts = Column(Integer, default=0)

    # Number of users who clicked 'Reject'
    rejects = Column(Integer, default=0)
