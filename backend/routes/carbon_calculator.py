from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db, CarbonEmission, User
from schemas import CarbonEmissionCreate, CarbonEmissionResponse, CarbonFootprintStats
from datetime import datetime, timedelta

router = APIRouter()

@router.post("/emissions", response_model=CarbonEmissionResponse)
async def log_emission(user_id: int, emission: CarbonEmissionCreate, db: Session = Depends(get_db)):
    """Log carbon emission"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_emission = CarbonEmission(
        user_id=user_id,
        category=emission.category,
        amount=emission.amount,
        description=emission.description
    )
    db.add(new_emission)
    db.commit()
    db.refresh(new_emission)
    return new_emission

@router.get("/emissions/{user_id}")
async def get_emissions(user_id: int, db: Session = Depends(get_db)):
    """Get user's emissions history"""
    emissions = db.query(CarbonEmission).filter(CarbonEmission.user_id == user_id).all()
    return emissions

@router.get("/stats/{user_id}", response_model=CarbonFootprintStats)
async def get_carbon_stats(user_id: int, db: Session = Depends(get_db)):
    """Get carbon footprint statistics"""
    # Total emissions
    total = db.query(func.sum(CarbonEmission.amount)).filter(
        CarbonEmission.user_id == user_id
    ).scalar() or 0.0
    
    # Monthly average
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    monthly_total = db.query(func.sum(CarbonEmission.amount)).filter(
        CarbonEmission.user_id == user_id,
        CarbonEmission.created_at >= thirty_days_ago
    ).scalar() or 0.0
    monthly_avg = monthly_total / 30
    
    # Annual total
    year_ago = datetime.utcnow() - timedelta(days=365)
    annual_total = db.query(func.sum(CarbonEmission.amount)).filter(
        CarbonEmission.user_id == user_id,
        CarbonEmission.created_at >= year_ago
    ).scalar() or 0.0
    
    # By category
    categories = db.query(
        CarbonEmission.category,
        func.sum(CarbonEmission.amount).label('total')
    ).filter(CarbonEmission.user_id == user_id).group_by(CarbonEmission.category).all()
    
    by_category = {cat: float(amt) for cat, amt in categories}
    
    return {
        "total_emissions": float(total),
        "monthly_average": float(monthly_avg),
        "annual_total": float(annual_total),
        "by_category": by_category
    }

@router.post("/calculate")
async def calculate_emissions(
    transportation_miles: float = 0,
    electricity_kwh: float = 0,
    natural_gas_therms: float = 0,
    water_gallons: float = 0
):
    """Calculate carbon emissions from various sources"""
    # Conversion factors (kg CO2e)
    transportation_factor = 0.41  # per mile (avg car)
    electricity_factor = 0.385    # per kWh
    gas_factor = 5.3              # per therm
    water_factor = 0.35           # per gallon
    
    emissions = {
        "transportation": transportation_miles * transportation_factor,
        "electricity": electricity_kwh * electricity_factor,
        "natural_gas": natural_gas_therms * gas_factor,
        "water": water_gallons * water_factor
    }
    
    total = sum(emissions.values())
    
    return {
        "breakdown": emissions,
        "total_kg_co2e": total,
        "total_metric_tons": total / 1000
    }
