# Carbon Footprint Tracker & Offset Marketplace

A comprehensive full-stack solution for tracking personal carbon emissions and investing in verified carbon offset projects.

## Features

✅ **Carbon Footprint Calculator**
- Track emissions from transportation, energy, food, and waste
- Calculate carbon impact from daily activities
- View detailed emission statistics and trends

✅ **Offset Marketplace**
- Browse verified carbon offset projects
- Invest in reforestation, renewable energy, and methane reduction
- Track your offsetting portfolio and impact

✅ **User Dashboard**
- Personalized carbon emission statistics
- Monthly and annual trends
- Offset portfolio tracking
- Real-time impact metrics

## Tech Stack

### Backend
- **Python FastAPI** - High-performance async API
- **SQLAlchemy** - ORM for database management
- **SQLite** - Development database

### Frontend
- **React 18** - Modern UI framework
- **Vite** - Lightning-fast build tool
- **Axios** - HTTP client for API calls

## Project Structure

```
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── database.py             # SQLAlchemy models and database config
│   ├── schemas.py              # Pydantic schemas for validation
│   ├── routes/
│   │   ├── auth.py             # User authentication endpoints
│   │   ├── carbon_calculator.py # Emission tracking endpoints
│   │   └── marketplace.py       # Offset marketplace endpoints
│   └── requirements.txt         # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Main React component
│   │   ├── main.jsx           # React entry point
│   │   └── index.css          # Styles
│   ├── index.html             # HTML template
│   ├── vite.config.js         # Vite configuration
│   └── package.json           # Node dependencies
│
├── SKILL.md                   # Project skill definition
└── README.md                  # This file
```

## Getting Started

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Create new user account
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile/{user_id}` - Get user profile

### Carbon Calculator
- `POST /api/carbon/emissions` - Log carbon emission
- `GET /api/carbon/emissions/{user_id}` - Get emission history
- `GET /api/carbon/stats/{user_id}` - Get carbon statistics
- `POST /api/carbon/calculate` - Calculate emissions from parameters

### Marketplace
- `GET /api/marketplace/offsets` - List available offset projects
- `GET /api/marketplace/offsets/{offset_id}` - Get offset details
- `POST /api/marketplace/purchase` - Purchase offset units
- `GET /api/marketplace/portfolio/{user_id}` - Get user's portfolio
- `GET /api/marketplace/stats` - Get marketplace statistics

## Database Models

### User
- id, username, email, password, full_name, is_active, created_at

### CarbonEmission
- id, user_id, category, amount, description, date, created_at

### CarbonOffset
- id, title, description, category, co2_reduction_per_unit, price_per_unit, available_units, provider, verified, created_at

### MarketplaceTransaction
- id, user_id, offset_id, units_purchased, total_price, co2_offset, transaction_date, status

## Emission Categories

- **Transportation** - Cars, flights, public transit
- **Energy** - Electricity, natural gas, heating
- **Food** - Diet-related emissions
- **Waste** - Landfill and recycling

## Offset Project Categories

- **Reforestation** - Tree planting projects
- **Renewable Energy** - Solar and wind projects
- **Methane Reduction** - Landfill and agricultural methane capture

## Future Enhancements

- Mobile app (iOS/Android) for on-the-go tracking
- Advanced analytics and ML-based predictions
- Social features and leaderboards
- Integration with IoT devices
- Blockchain-based carbon credits
- Real-time carbon tracking with APIs
- Gamification and rewards system

## Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## Contributing

Contributions are welcome! Please create a pull request with your improvements.

## License

MIT License - see LICENSE file for details

## Contact & Support

For questions or issues, please open a GitHub issue or contact the development team.

---

**Together, let's make carbon footprint tracking accessible and offset investment impactful!** 🌱
