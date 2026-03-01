from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from database import get_db, CarbonEmission, MarketplaceTransaction, User
from datetime import datetime, timedelta
import json

router = APIRouter()

@router.get("/emissions-trends/{user_id}")
async def get_emission_trends(user_id: int, days: int = 30, db: Session = Depends(get_db)):
    """Get emission trends over time"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get daily totals
    daily_emissions = db.query(
        func.date(CarbonEmission.created_at).label('date'),
        func.sum(CarbonEmission.amount).label('total')
    ).filter(
        and_(
            CarbonEmission.user_id == user_id,
            CarbonEmission.created_at >= start_date
        )
    ).group_by(func.date(CarbonEmission.created_at)).all()
    
    trends = [
        {"date": str(date), "emissions": float(total or 0)}
        for date, total in daily_emissions
    ]
    
    return {
        "period_days": days,
        "start_date": start_date.isoformat(),
        "trends": trends,
        "total_period_emissions": sum(t["emissions"] for t in trends)
    }

@router.get("/category-breakdown/{user_id}")
async def get_category_breakdown(user_id: int, period: str = "monthly", db: Session = Depends(get_db)):
    """Get detailed category breakdown with percentages"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Determine time range
    if period == "monthly":
        start_date = datetime.utcnow() - timedelta(days=30)
    elif period == "yearly":
        start_date = datetime.utcnow() - timedelta(days=365)
    else:
        start_date = datetime.utcnow() - timedelta(days=7)
    
    # Get breakdown by category
    breakdown = db.query(
        CarbonEmission.category,
        func.sum(CarbonEmission.amount).label('total'),
        func.count(CarbonEmission.id).label('count'),
        func.avg(CarbonEmission.amount).label('average')
    ).filter(
        and_(
            CarbonEmission.user_id == user_id,
            CarbonEmission.created_at >= start_date
        )
    ).group_by(CarbonEmission.category).all()
    
    total_emissions = sum(b.total for b in breakdown)
    
    categories = []
    for category, total, count, average in breakdown:
        percentage = (total / total_emissions * 100) if total_emissions > 0 else 0
        categories.append({
            "category": category,
            "total_emissions": float(total),
            "percentage": float(percentage),
            "count": count,
            "average_per_entry": float(average)
        })
    
    # Sort by emissions descending
    categories.sort(key=lambda x: x["total_emissions"], reverse=True)
    
    return {
        "period": period,
        "total_emissions": float(total_emissions),
        "categories": categories,
        "highest_category": categories[0]["category"] if categories else None,
        "recommendation": get_reduction_recommendation(categories)
    }

@router.get("/comparison/{user_id}")
async def get_user_comparison(user_id: int, metric: str = "monthly_average", db: Session = Depends(get_db)):
    """Compare user's emissions with averages"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user's average
    user_avg = db.query(func.avg(CarbonEmission.amount)).filter(
        CarbonEmission.user_id == user_id
    ).scalar() or 0.0
    
    # Get global average
    global_avg = db.query(func.avg(CarbonEmission.amount)).scalar() or 0.0
    
    # Get user's total
    user_total = db.query(func.sum(CarbonEmission.amount)).filter(
        CarbonEmission.user_id == user_id
    ).scalar() or 0.0
    
    # Get all users' total for context
    all_users_total = db.query(func.sum(CarbonEmission.amount)).scalar() or 1.0
    
    return {
        "user_average": float(user_avg),
        "global_average": float(global_avg),
        "user_total": float(user_total),
        "global_total": float(all_users_total),
        "user_percentile": calculate_percentile(user_total, all_users_total),
        "status": "below_average" if user_avg < global_avg else "above_average",
        "message": f"Your emissions are {'below' if user_avg < global_avg else 'above'} the global average by {abs(user_avg - global_avg):.2f} kg CO2e"
    }

@router.get("/offset-impact/{user_id}")
async def get_offset_impact(user_id: int, db: Session = Depends(get_db)):
    """Get the impact of user's offset investments"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get total emissions
    total_emissions = db.query(func.sum(CarbonEmission.amount)).filter(
        CarbonEmission.user_id == user_id
    ).scalar() or 0.0
    
    # Get total offset purchased
    total_offset = db.query(func.sum(MarketplaceTransaction.co2_offset)).filter(
        MarketplaceTransaction.user_id == user_id
    ).scalar() or 0.0
    
    # Get total invested
    total_invested = db.query(func.sum(MarketplaceTransaction.total_price)).filter(
        MarketplaceTransaction.user_id == user_id
    ).scalar() or 0.0
    
    # Calculate impact
    net_emissions = total_emissions - total_offset
    offset_percentage = (total_offset / total_emissions * 100) if total_emissions > 0 else 0
    cost_per_ton = (total_invested / (total_offset / 1000)) if total_offset > 0 else 0
    
    return {
        "total_emissions_kg": float(total_emissions),
        "total_offset_kg": float(total_offset),
        "net_emissions_kg": float(net_emissions),
        "offset_percentage": float(offset_percentage),
        "total_invested_usd": float(total_invested),
        "cost_per_metric_ton_usd": float(cost_per_ton),
        "carbon_neutral": net_emissions <= 0,
        "impact_summary": f"You have offset {offset_percentage:.1f}% of your carbon emissions by investing ${total_invested:.2f}"
    }

@router.get("/goals/{user_id}")
async def get_goals(user_id: int, db: Session = Depends(get_db)):
    """Get carbon reduction goals and progress"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get current month's emissions
    month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    current_month_emissions = db.query(func.sum(CarbonEmission.amount)).filter(
        and_(
            CarbonEmission.user_id == user_id,
            CarbonEmission.created_at >= month_start
        )
    ).scalar() or 0.0
    
    # Get last month's emissions
    last_month_end = month_start - timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)
    last_month_emissions = db.query(func.sum(CarbonEmission.amount)).filter(
        and_(
            CarbonEmission.user_id == user_id,
            CarbonEmission.created_at >= last_month_start,
            CarbonEmission.created_at <= last_month_end
        )
    ).scalar() or 0.0
    
    # Calculate goals
    reduction_goal = last_month_emissions * 0.1  # 10% reduction goal
    current_progress = max(0, last_month_emissions - current_month_emissions)
    goal_achievement = (current_progress / reduction_goal * 100) if reduction_goal > 0 else 0
    
    return {
        "last_month_emissions": float(last_month_emissions),
        "current_month_emissions": float(current_month_emissions),
        "reduction_goal_kg": float(reduction_goal),
        "current_progress_kg": float(current_progress),
        "goal_achievement_percentage": float(min(goal_achievement, 100)),
        "goal_status": "on_track" if current_progress >= reduction_goal else "needs_improvement",
        "days_remaining": (datetime.utcnow().replace(day=1) + timedelta(days=32)).replace(day=1).day
    }

def get_reduction_recommendation(categories):
    """Get recommendation based on category breakdown"""
    if not categories:
        return "Start tracking your emissions to get personalized recommendations"
    
    highest_category = categories[0]["category"]
    
    recommendations = {
        "transportation": "Consider using public transport, carpooling, or switching to electric vehicles",
        "energy": "Improve home insulation, use LED bulbs, and switch to renewable energy sources",
        "food": "Reduce meat consumption, especially beef, and support local farmers",
        "waste": "Reduce, reuse, and recycle. Compost organic waste when possible"
    }
    
    return recommendations.get(
        highest_category,
        f"Focus on reducing {highest_category} emissions"
    )

def calculate_percentile(user_value, total_value):
    """Calculate user's percentile rank"""
    if total_value == 0:
        return 50
    percentage = (user_value / total_value) * 100
    return min(percentage, 100)
