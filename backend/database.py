from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from typing import Optional

# Database URL (SQLite for development)
DATABASE_URL = "sqlite:///./carbon_tracker.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class CarbonEmission(Base):
    __tablename__ = "carbon_emissions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    category = Column(String)  # transportation, energy, food, waste
    amount = Column(Float)  # in kg CO2e
    description = Column(String, nullable=True)
    date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

class CarbonOffset(Base):
    __tablename__ = "carbon_offsets"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    category = Column(String)  # reforestation, renewable_energy, methane_reduction
    co2_reduction_per_unit = Column(Float)  # kg CO2e reduced per unit
    price_per_unit = Column(Float)  # USD per unit
    available_units = Column(Integer)
    provider = Column(String)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class MarketplaceTransaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    offset_id = Column(Integer, ForeignKey("carbon_offsets.id"))
    units_purchased = Column(Integer)
    total_price = Column(Float)
    co2_offset = Column(Float)
    transaction_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="completed")  # pending, completed, failed

# Create tables
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
