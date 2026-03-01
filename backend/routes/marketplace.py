from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db, CarbonOffset, MarketplaceTransaction, User
from schemas import CarbonOffsetCreate, CarbonOffsetResponse, TransactionCreate, TransactionResponse, UserPortfolio

router = APIRouter()

@router.post("/offsets", response_model=CarbonOffsetResponse)
async def create_offset(offset: CarbonOffsetCreate, db: Session = Depends(get_db)):
    """Create new carbon offset project (admin only)"""
    new_offset = CarbonOffset(
        title=offset.title,
        description=offset.description,
        category=offset.category,
        co2_reduction_per_unit=offset.co2_reduction_per_unit,
        price_per_unit=offset.price_per_unit,
        available_units=offset.available_units,
        provider=offset.provider
    )
    db.add(new_offset)
    db.commit()
    db.refresh(new_offset)
    return new_offset

@router.get("/offsets", response_model=list[CarbonOffsetResponse])
async def list_offsets(
    category: str = None,
    verified_only: bool = False,
    db: Session = Depends(get_db)
):
    """List available carbon offset projects"""
    query = db.query(CarbonOffset)
    
    if verified_only:
        query = query.filter(CarbonOffset.verified == True)
    
    if category:
        query = query.filter(CarbonOffset.category == category)
    
    query = query.filter(CarbonOffset.available_units > 0)
    return query.all()

@router.get("/offsets/{offset_id}", response_model=CarbonOffsetResponse)
async def get_offset(offset_id: int, db: Session = Depends(get_db)):
    """Get offset project details"""
    offset = db.query(CarbonOffset).filter(CarbonOffset.id == offset_id).first()
    if not offset:
        raise HTTPException(status_code=404, detail="Offset not found")
    return offset

@router.post("/purchase")
async def purchase_offset(user_id: int, transaction: TransactionCreate, db: Session = Depends(get_db)):
    """Purchase carbon offset units"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    offset = db.query(CarbonOffset).filter(CarbonOffset.id == transaction.offset_id).first()
    if not offset:
        raise HTTPException(status_code=404, detail="Offset not found")
    
    if offset.available_units < transaction.units_purchased:
        raise HTTPException(status_code=400, detail="Not enough units available")
    
    total_price = offset.price_per_unit * transaction.units_purchased
    co2_offset = offset.co2_reduction_per_unit * transaction.units_purchased
    
    new_transaction = MarketplaceTransaction(
        user_id=user_id,
        offset_id=transaction.offset_id,
        units_purchased=transaction.units_purchased,
        total_price=total_price,
        co2_offset=co2_offset
    )
    
    # Update available units
    offset.available_units -= transaction.units_purchased
    
    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)
    
    return {
        "transaction": new_transaction,
        "message": f"Successfully purchased {transaction.units_purchased} units",
        "co2_offset_kg": co2_offset,
        "cost_usd": total_price
    }

@router.get("/portfolio/{user_id}", response_model=UserPortfolio)
async def get_portfolio(user_id: int, db: Session = Depends(get_db)):
    """Get user's offset portfolio"""
    transactions = db.query(MarketplaceTransaction).filter(
        MarketplaceTransaction.user_id == user_id
    ).all()
    
    total_invested = db.query(func.sum(MarketplaceTransaction.total_price)).filter(
        MarketplaceTransaction.user_id == user_id
    ).scalar() or 0.0
    
    total_co2_offset = db.query(func.sum(MarketplaceTransaction.co2_offset)).filter(
        MarketplaceTransaction.user_id == user_id
    ).scalar() or 0.0
    
    return {
        "total_invested": float(total_invested),
        "total_co2_offset": float(total_co2_offset),
        "offsets_purchased": len(transactions),
        "transactions": transactions
    }

@router.get("/marketplace/stats")
async def get_marketplace_stats(db: Session = Depends(get_db)):
    """Get overall marketplace statistics"""
    total_offsets = db.query(func.count(CarbonOffset.id)).scalar()
    total_transactions = db.query(func.count(MarketplaceTransaction.id)).scalar()
    total_co2_offset = db.query(func.sum(MarketplaceTransaction.co2_offset)).scalar() or 0.0
    total_revenue = db.query(func.sum(MarketplaceTransaction.total_price)).scalar() or 0.0
    
    return {
        "total_offset_projects": total_offsets,
        "total_transactions": total_transactions,
        "total_co2_offset_kg": float(total_co2_offset),
        "total_revenue_usd": float(total_revenue),
        "average_project_price": float(total_revenue / total_transactions) if total_transactions > 0 else 0
    }
