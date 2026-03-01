import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
from main import app

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

# Test Authentication
class TestAuthentication:
    def test_register_user(self):
        response = client.post("/api/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123",
            "full_name": "Test User"
        })
        assert response.status_code == 200
        assert response.json()["username"] == "testuser"
        assert response.json()["email"] == "test@example.com"

    def test_register_duplicate_email(self):
        client.post("/api/auth/register", json={
            "username": "user1",
            "email": "duplicate@example.com",
            "password": "pass123",
            "full_name": "User One"
        })
        response = client.post("/api/auth/register", json={
            "username": "user2",
            "email": "duplicate@example.com",
            "password": "pass123",
            "full_name": "User Two"
        })
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    def test_login_user(self):
        client.post("/api/auth/register", json={
            "username": "logintest",
            "email": "login@example.com",
            "password": "loginpass",
            "full_name": "Login Test"
        })
        response = client.post("/api/auth/login", params={
            "username": "logintest",
            "password": "loginpass"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert response.json()["token_type"] == "bearer"

    def test_login_invalid_credentials(self):
        response = client.post("/api/auth/login", params={
            "username": "nonexistent",
            "password": "wrongpass"
        })
        assert response.status_code == 401

    def test_get_profile(self):
        register_response = client.post("/api/auth/register", json={
            "username": "profiletest",
            "email": "profile@example.com",
            "password": "profilepass",
            "full_name": "Profile Test"
        })
        user_id = register_response.json()["id"]
        
        response = client.get(f"/api/auth/profile/{user_id}")
        assert response.status_code == 200
        assert response.json()["username"] == "profiletest"

# Test Carbon Calculator
class TestCarbonCalculator:
    def test_calculate_emissions(self):
        response = client.post("/api/carbon/calculate", json={
            "transportation_miles": 100,
            "electricity_kwh": 500,
            "natural_gas_therms": 10,
            "water_gallons": 200
        })
        assert response.status_code == 200
        data = response.json()
        assert "breakdown" in data
        assert "total_kg_co2e" in data
        assert "total_metric_tons" in data
        # Verify calculation: 100*0.41 + 500*0.385 + 10*5.3 + 200*0.35
        expected_total = (100 * 0.41) + (500 * 0.385) + (10 * 5.3) + (200 * 0.35)
        assert abs(data["total_kg_co2e"] - expected_total) < 0.01

    def test_calculate_emissions_zero_values(self):
        response = client.post("/api/carbon/calculate", json={
            "transportation_miles": 0,
            "electricity_kwh": 0,
            "natural_gas_therms": 0,
            "water_gallons": 0
        })
        assert response.status_code == 200
        assert response.json()["total_kg_co2e"] == 0.0

    def test_log_emission(self):
        # First register a user
        user_response = client.post("/api/auth/register", json={
            "username": "emissionuser",
            "email": "emission@example.com",
            "password": "pass123",
            "full_name": "Emission User"
        })
        user_id = user_response.json()["id"]
        
        response = client.post(f"/api/carbon/emissions", params={"user_id": user_id}, json={
            "category": "transportation",
            "amount": 50.5,
            "description": "Drive to work"
        })
        assert response.status_code == 200
        assert response.json()["category"] == "transportation"
        assert response.json()["amount"] == 50.5

    def test_get_emissions(self):
        user_response = client.post("/api/auth/register", json={
            "username": "emissionhistory",
            "email": "history@example.com",
            "password": "pass123",
            "full_name": "History User"
        })
        user_id = user_response.json()["id"]
        
        # Add some emissions
        client.post(f"/api/carbon/emissions", params={"user_id": user_id}, json={
            "category": "transportation",
            "amount": 30.0,
            "description": "Car trip"
        })
        client.post(f"/api/carbon/emissions", params={"user_id": user_id}, json={
            "category": "energy",
            "amount": 20.0,
            "description": "Electricity"
        })
        
        response = client.get(f"/api/carbon/emissions/{user_id}")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_get_carbon_stats(self):
        user_response = client.post("/api/auth/register", json={
            "username": "statsuser",
            "email": "stats@example.com",
            "password": "pass123",
            "full_name": "Stats User"
        })
        user_id = user_response.json()["id"]
        
        # Add emissions
        client.post(f"/api/carbon/emissions", params={"user_id": user_id}, json={
            "category": "transportation",
            "amount": 100.0
        })
        client.post(f"/api/carbon/emissions", params={"user_id": user_id}, json={
            "category": "energy",
            "amount": 50.0
        })
        
        response = client.get(f"/api/carbon/stats/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["total_emissions"] == 150.0
        assert "by_category" in data
        assert data["by_category"]["transportation"] == 100.0
        assert data["by_category"]["energy"] == 50.0

# Test Marketplace
class TestMarketplace:
    def test_create_offset(self):
        response = client.post("/api/marketplace/offsets", json={
            "title": "Reforestation Project",
            "description": "Plant 1000 trees in Amazon",
            "category": "reforestation",
            "co2_reduction_per_unit": 100.0,
            "price_per_unit": 10.0,
            "available_units": 500,
            "provider": "Carbon Trust"
        })
        assert response.status_code == 200
        assert response.json()["title"] == "Reforestation Project"

    def test_list_offsets(self):
        client.post("/api/marketplace/offsets", json={
            "title": "Solar Farm",
            "description": "Build solar farm",
            "category": "renewable_energy",
            "co2_reduction_per_unit": 200.0,
            "price_per_unit": 15.0,
            "available_units": 300,
            "provider": "SolarCorp"
        })
        
        response = client.get("/api/marketplace/offsets")
        assert response.status_code == 200
        assert len(response.json()) > 0

    def test_get_offset(self):
        create_response = client.post("/api/marketplace/offsets", json={
            "title": "Wind Energy",
            "description": "Wind turbine project",
            "category": "renewable_energy",
            "co2_reduction_per_unit": 150.0,
            "price_per_unit": 12.0,
            "available_units": 200,
            "provider": "WindEnergy"
        })
        offset_id = create_response.json()["id"]
        
        response = client.get(f"/api/marketplace/offsets/{offset_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Wind Energy"

    def test_purchase_offset(self):
        # Create user
        user_response = client.post("/api/auth/register", json={
            "username": "buyeruser",
            "email": "buyer@example.com",
            "password": "pass123"
        })
        user_id = user_response.json()["id"]
        
        # Create offset
        offset_response = client.post("/api/marketplace/offsets", json={
            "title": "Test Offset",
            "description": "Test project",
            "category": "reforestation",
            "co2_reduction_per_unit": 50.0,
            "price_per_unit": 5.0,
            "available_units": 100,
            "provider": "TestProvider"
        })
        offset_id = offset_response.json()["id"]
        
        # Purchase offset
        response = client.post(f"/api/marketplace/purchase", params={"user_id": user_id}, json={
            "offset_id": offset_id,
            "units_purchased": 10
        })
        assert response.status_code == 200
        assert response.json()["cost_usd"] == 50.0
        assert response.json()["co2_offset_kg"] == 500.0

    def test_purchase_insufficient_units(self):
        # Create user
        user_response = client.post("/api/auth/register", json={
            "username": "insufficientuser",
            "email": "insufficient@example.com",
            "password": "pass123"
        })
        user_id = user_response.json()["id"]
        
        # Create offset with limited units
        offset_response = client.post("/api/marketplace/offsets", json={
            "title": "Limited Offset",
            "description": "Limited units",
            "category": "reforestation",
            "co2_reduction_per_unit": 100.0,
            "price_per_unit": 20.0,
            "available_units": 5,
            "provider": "LimitedCorp"
        })
        offset_id = offset_response.json()["id"]
        
        # Try to purchase more than available
        response = client.post(f"/api/marketplace/purchase", params={"user_id": user_id}, json={
            "offset_id": offset_id,
            "units_purchased": 10
        })
        assert response.status_code == 400

    def test_get_portfolio(self):
        # Create user
        user_response = client.post("/api/auth/register", json={
            "username": "portfoliouser",
            "email": "portfolio@example.com",
            "password": "pass123"
        })
        user_id = user_response.json()["id"]
        
        # Create and purchase offset
        offset_response = client.post("/api/marketplace/offsets", json={
            "title": "Portfolio Offset",
            "description": "For portfolio test",
            "category": "reforestation",
            "co2_reduction_per_unit": 100.0,
            "price_per_unit": 10.0,
            "available_units": 100,
            "provider": "PortfolioCorp"
        })
        offset_id = offset_response.json()["id"]
        
        client.post(f"/api/marketplace/purchase", params={"user_id": user_id}, json={
            "offset_id": offset_id,
            "units_purchased": 5
        })
        
        response = client.get(f"/api/marketplace/portfolio/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["total_invested"] == 50.0
        assert data["total_co2_offset"] == 500.0
        assert data["offsets_purchased"] == 1

    def test_marketplace_stats(self):
        response = client.get("/api/marketplace/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_offset_projects" in data
        assert "total_transactions" in data
        assert "total_co2_offset_kg" in data
        assert "total_revenue_usd" in data

# Test Health Check
class TestHealth:
    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
