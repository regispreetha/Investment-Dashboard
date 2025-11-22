# Investment Portfolio Dashboard

A comprehensive investment portfolio dashboard that aggregates data from multiple brokerage accounts (E*TRADE, Robinhood, Moomoo, Vanguard) with real-time updates and advanced performance analytics.

## Features

### Core Functionality
- **Multi-Account Integration**: Connect multiple brokerage accounts (Robinhood, E*TRADE, Moomoo, Vanguard)
- **Real-Time Portfolio Overview**: Track total value, gains/losses across all accounts
- **Holdings Management**: View and analyze all your positions in one place
- **Performance Analytics**: Daily, weekly, monthly, YTD, and overall returns
- **Data Visualization**: Interactive charts showing portfolio performance, asset allocation, and sector diversification

### Dashboard Features
- Portfolio value timeline charts with multiple time periods
- Asset allocation breakdown (stocks, ETFs, crypto, etc.)
- Sector/industry diversification analysis
- Top performers and losers tracking
- Individual account breakdowns
- Transaction history

### Advanced Analytics
- **Risk Metrics**: Volatility, Sharpe ratio, maximum drawdown
- **Diversification Analysis**: Concentration ratios, Herfindahl index
- **Dividend Tracking**: Income summary and breakdown by symbol
- **Tax-Loss Harvesting**: Identify opportunities for tax optimization
- **Performance Comparison**: Benchmark against market indices

### Security
- Encrypted credential storage using Fernet encryption
- JWT-based authentication
- Secure API endpoints
- Environment variable configuration

## Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT tokens
- **Encryption**: Cryptography (Fernet)
- **ORM**: SQLAlchemy

### Frontend
- **Framework**: React 18
- **State Management**: TanStack Query (React Query)
- **Routing**: React Router v6
- **Charts**: Recharts
- **Styling**: Custom CSS with CSS variables for theming

### Brokerage APIs
- **Robinhood**: robin-stocks (functional)
- **E*TRADE**: pyetrade (stub - requires OAuth setup)
- **Moomoo**: Custom integration (stub - requires Futu API)
- **Vanguard**: Limited support (no public API)

## Project Structure

```
investment-dashboard/
├── backend/
│   ├── app.py                    # Main FastAPI application
│   ├── config/
│   │   ├── settings.py           # Configuration management
│   │   └── .env.example          # Environment variables template
│   ├── database/
│   │   ├── database.py           # Database connection
│   │   └── models.py             # SQLAlchemy models
│   ├── routers/
│   │   ├── auth.py               # Authentication endpoints
│   │   ├── accounts.py           # Account management endpoints
│   │   ├── portfolio.py          # Portfolio data endpoints
│   │   └── analytics.py          # Analytics endpoints
│   ├── services/
│   │   ├── base_broker.py        # Base broker interface
│   │   ├── robinhood_api.py      # Robinhood integration
│   │   ├── etrade_api.py         # E*TRADE integration
│   │   ├── moomoo_api.py         # Moomoo integration
│   │   ├── vanguard_api.py       # Vanguard integration
│   │   └── broker_factory.py     # Broker factory pattern
│   └── utils/
│       ├── security.py           # Encryption & auth utilities
│       └── helpers.py            # Helper functions
├── frontend/
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── api/
│       │   └── client.js         # API client with axios
│       ├── components/
│       │   ├── Auth/             # Login & registration
│       │   ├── Layout/           # Header & sidebar
│       │   ├── Dashboard/        # Main dashboard components
│       │   ├── Accounts/         # Account management
│       │   └── Analytics/        # Analytics page
│       ├── App.js                # Main app component
│       └── index.js              # Entry point
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Clone the repository**
   ```bash
   cd Investment-Dashboard
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp config/.env.example config/.env
   ```

5. **Edit `config/.env` and set required variables**
   ```env
   SECRET_KEY=your-secret-key-generate-a-random-string
   ENCRYPTION_KEY=generate-with-python-fernet-generate-key
   DATABASE_URL=sqlite:///./investment_dashboard.db
   ```

   To generate encryption key:
   ```python
   from cryptography.fernet import Fernet
   print(Fernet.generate_key().decode())
   ```

6. **Run the backend**
   ```bash
   cd backend
   python app.py
   ```

   The API will be available at `http://localhost:8000`
   API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**
   ```bash
   npm start
   ```

   The frontend will be available at `http://localhost:3000`

## Usage

### 1. Register an Account
- Navigate to `http://localhost:3000`
- Click "Register" and create an account
- Log in with your credentials

### 2. Add Brokerage Accounts
- Go to "Accounts" page
- Click "Add Account"
- Select broker (currently Robinhood is fully functional)
- Enter credentials (they will be encrypted)
- Click "Add Account"

### 3. Sync Account Data
- After adding an account, it will automatically sync
- Click the refresh icon to manually sync anytime
- View sync status and last sync time

### 4. View Dashboard
- Navigate to "Dashboard" to see:
  - Total portfolio value
  - Gain/loss across all accounts
  - Performance charts
  - Asset and sector allocation
  - Top performers and losers
  - Holdings table

### 5. Analyze Portfolio
- Go to "Analytics" for:
  - Diversification metrics
  - Risk analysis (volatility, Sharpe ratio)
  - Dividend income tracking
  - Tax-loss harvesting opportunities

## Configuration

### Broker-Specific Setup

#### Robinhood
- Username and password required
- MFA code (if 2FA is enabled)
- Uses unofficial `robin-stocks` library

#### E*TRADE
- Requires API key approval from E*TRADE
- OAuth authentication flow (not yet implemented)
- Consumer key and secret needed

#### Moomoo (Futu)
- Requires FutuOpenD desktop application
- API key and secret
- Local gateway connection

#### Vanguard
- No official API available
- Currently supports manual CSV import (stub)
- Consider using Plaid or Yodlee for integration

### Database

**SQLite (Development)**
- Default configuration
- File-based database
- No additional setup required

**PostgreSQL (Production)**
- Update `DATABASE_URL` in `.env`:
  ```
  DATABASE_URL=postgresql://user:password@localhost/investment_dashboard
  ```

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

### Main Endpoints

**Authentication**
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info

**Accounts**
- `GET /api/accounts/` - List all accounts
- `POST /api/accounts/` - Add new brokerage account
- `POST /api/accounts/sync` - Sync account data
- `DELETE /api/accounts/{id}` - Delete account

**Portfolio**
- `GET /api/portfolio/overview` - Portfolio summary
- `GET /api/portfolio/holdings` - All holdings
- `GET /api/portfolio/allocation/asset` - Asset allocation
- `GET /api/portfolio/allocation/sector` - Sector allocation
- `GET /api/portfolio/transactions` - Transaction history
- `GET /api/portfolio/top-performers` - Best performers
- `GET /api/portfolio/top-losers` - Worst performers

**Analytics**
- `GET /api/analytics/performance/{period}` - Performance metrics
- `GET /api/analytics/diversification` - Diversification analysis
- `GET /api/analytics/risk-metrics` - Risk calculations
- `GET /api/analytics/dividend-summary` - Dividend tracking
- `GET /api/analytics/tax-loss-harvesting` - Tax optimization

## Features in Detail

### Real-Time Updates
- Portfolio data refreshes every minute
- Manual sync available for immediate updates
- Background task processing for account synchronization

### Performance Tracking
- Multiple time periods: 1D, 1W, 1M, 3M, 6M, YTD, 1Y, 5Y, ALL
- Historical snapshots for trend analysis
- Percentage and absolute return calculations

### Security Features
- Passwords hashed with bcrypt
- Credentials encrypted with Fernet (symmetric encryption)
- JWT tokens with expiration
- CORS protection
- SQL injection prevention via ORM

### Dark/Light Theme
- Toggle between themes
- Preference saved in localStorage
- CSS variables for easy customization

## Development

### Adding a New Broker

1. Create new broker service in `backend/services/`:
   ```python
   from backend.services.base_broker import BaseBroker

   class NewBrokerAPI(BaseBroker):
       async def authenticate(self):
           # Implementation

       async def get_holdings(self):
           # Implementation
       # ... implement other methods
   ```

2. Register in `broker_factory.py`:
   ```python
   SUPPORTED_BROKERS = {
       "newbroker": NewBrokerAPI,
       # ...
   }
   ```

3. Add credential fields in `AddAccountModal.js`

### Running Tests

```bash
# Backend tests (when implemented)
pytest backend/tests/

# Frontend tests
cd frontend
npm test
```

## Deployment

### Backend (Production)

1. **Set production environment variables**
   ```env
   ENVIRONMENT=production
   DEBUG=False
   DATABASE_URL=postgresql://user:pass@host/db
   ```

2. **Use production ASGI server**
   ```bash
   pip install gunicorn
   gunicorn backend.app:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

3. **Or use uvicorn directly**
   ```bash
   uvicorn backend.app:app --host 0.0.0.0 --port 8000 --workers 4
   ```

### Frontend (Production)

1. **Build for production**
   ```bash
   cd frontend
   npm run build
   ```

2. **Serve with nginx or similar**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;

       location / {
           root /path/to/frontend/build;
           try_files $uri /index.html;
       }

       location /api {
           proxy_pass http://localhost:8000;
       }
   }
   ```

## Troubleshooting

### Common Issues

**Authentication fails for Robinhood**
- Ensure username/password are correct
- If MFA is enabled, provide the current code
- Robinhood may block automated access - try from paper/sandbox mode

**Database errors**
- Ensure database file is writable
- Check DATABASE_URL configuration
- Run migrations if using Alembic

**CORS errors**
- Verify ALLOWED_ORIGINS in `.env`
- Check frontend is running on allowed origin

**Missing data in charts**
- Account needs to be synced first
- Historical snapshots accumulate over time
- Initial sync may take a few minutes

## Security Considerations

- **Never commit `.env` file** - contains sensitive credentials
- **Use strong SECRET_KEY** - generate random 32+ character string
- **Rotate encryption keys** periodically in production
- **Enable HTTPS** in production
- **Use environment-specific credentials** - separate dev/prod
- **Implement rate limiting** for API endpoints
- **Regular security audits** of dependencies

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

This project is for educational purposes. Please review the terms of service for each brokerage API before using in production.

## Disclaimer

This software is provided as-is for educational purposes. The authors are not responsible for any financial losses or security breaches resulting from the use of this software. Always ensure you comply with your brokerage's terms of service and API usage policies.

## Roadmap

- [ ] Real-time WebSocket updates
- [ ] Mobile app (React Native)
- [ ] Plaid integration for broader broker support
- [ ] PDF report generation
- [ ] Email alerts for price movements
- [ ] Portfolio rebalancing suggestions
- [ ] Benchmark comparison (S&P 500, etc.)
- [ ] Multi-user support with sharing
- [ ] Two-factor authentication
- [ ] Export to CSV/Excel

## Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with ❤️ for investors who want better portfolio visibility**
