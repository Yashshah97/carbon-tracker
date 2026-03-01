from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# Auth Schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Carbon Emission Schemas
class CarbonEmissionCreate(BaseModel):
    category: str  # transportation, energy, food, waste
    amount: float
    description: Optional[str] = None

class CarbonEmissionResponse(BaseModel):
    id: int
    user_id: int
    category: str
    amount: float
    description: Optional[str]
    date: datetime
    created_at: datetime

    class Config:
        from_attributes = True

class CarbonFootprintStats(BaseModel):
    total_emissions: float
    monthly_average: float
    annual_total: float
    by_category: dict

# Offset Schemas
class CarbonOffsetCreate(BaseModel):
    title: str
    description: str
    category: str
    co2_reduction_per_unit: float
    price_per_unit: float
    available_units: int
    provider: str

class CarbonOffsetResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    co2_reduction_per_unit: float
    price_per_unit: float
    available_units: int
    provider: str
    verified: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Marketplace Transaction Schemas
class TransactionCreate(BaseModel):
    offset_id: int
    units_purchased: int

class TransactionResponse(BaseModel):
    id: int
    user_id: int
    offset_id: int
    units_purchased: int
    total_price: float
    co2_offset: float
    transaction_date: datetime
    status: str

    class Config:
        from_attributes = True

class UserPortfolio(BaseModel):
    total_invested: float
    total_co2_offset: float
    offsets_purchased: int
    transactions: list[TransactionResponse]
