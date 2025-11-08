from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
Base = declarative_base()


class PersonTable(Base):
    """SQLAlchemy ORM model for persons table"""
    __tablename__ = 'persons'

    id = Column(String(255), primary_key=True)
    name = Column(String(255), nullable=False)
    language = Column(String(64), nullable=False)
    bio = Column(Text, nullable=False)
    version = Column(String(64), nullable=False)
