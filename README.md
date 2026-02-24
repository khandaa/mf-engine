Backend (mf-backend/):
- app.py - Flask API with all endpoints
- etl.py - ETL script with ThreadPoolExecutor for parallel MFAPI calls
- classifier.py - Fund category classification (EQUITY/DEBT/HYBRID)
- analytics.py - Rolling returns, volatility, Sharpe ratio, drawdown
- rankings.py - Composite scoring algorithm
- sip_engine.py - SIP calculator with XIRR calculation
Frontend (mf-frontend/):
- Fund listing with search/filter
- Fund detail with NAV charts (recharts)
- Category views
- Rankings dashboard
- SIP calculator with comparison
API Endpoints:
- /api/schemes - List funds
- /api/categories - Category list
- /api/rankings - Fund rankings
- /api/analytics/<code> - Performance metrics
- /api/sip/calculate - SIP returns
- /api/sip/compare - Compare funds
To run:
1. Backend: cd mf-backend && python app.py
2. Frontend: cd mf-frontend && npm start
3. ETL: cd mf-backend && python etl.py full

Database stats:
- 37,444 schemes
- 3,096,162 NAV records
- 37,444 fund category classifications
- 896 rankings calculated
To run the application:
# Start backend (already running on port 5001)
cd mf-backend && python app.py
# Start frontend
cd mf-frontend && npm start
API Endpoints:
- /api/schemes - List funds
- /api/categories - Categories
- /api/rankings - Fund rankings
- /api/analytics/<code> - Performance metrics
- /api/sip/calculate - SIP calculator
- /api/watchlists - Watchlist management
- /api/compare - Compare funds