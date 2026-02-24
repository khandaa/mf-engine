# MF Recommendation Engine - Design Document

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              FRONTEND (React)                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │
│  │   Dashboard │  │  Fund List  │  │   Ranking   │  │   SIP Calculator   │   │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘   │
│         │                │                │                    │             │
│         └────────────────┴────────────────┴────────────────────┘             │
│                                    │                                           │
│                              ┌─────▼─────┐                                     │
│                              │   REST   │                                     │
│                              │    API   │                                     │
│                              └─────┬─────┘                                     │
└────────────────────────────────────┼───────────────────────────────────────────┘
                                     │
┌────────────────────────────────────┼───────────────────────────────────────────┐
│                              BACKEND (Python)                                  │
│                              ┌─────▼─────┐                                     │
│                              │   Flask   │                                     │
│                              │  / FastAPI│                                     │
│                              └─────┬─────┘                                     │
│         ┌─────────────────────────┼─────────────────────────┐                 │
│         │                         │                         │                 │
│  ┌──────▼──────┐          ┌───────▼───────┐        ┌───────▼───────┐         │
│  │ Analytics   │          │    Ranking    │        │    SIP        │         │
│  │   Engine    │          │    Engine     │        │   Engine      │         │
│  └──────┬──────┘          └───────────────┘        └───────────────┘         │
│         │                                                                   │
│  ┌──────▼──────┐          ┌─────────────────────────────────────┐            │
│  │  Category  │          │          Classification Engine        │            │
│  │ Classifier │          │  (Equity | Debt | Hybrid)             │            │
│  └────────────┘          └─────────────────────────────────────┘            │
└────────────────────────────────────┼───────────────────────────────────────────┘
                                     │
┌────────────────────────────────────┼───────────────────────────────────────────┐
│                           DATA LAYER (SQLite)                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │
│  │   schemes   │  │    nav      │  │  category   │  │   rankings         │   │
│  │    table    │  │   history   │  │  mapping    │  │     table          │   │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────────┘   │
└────────────────────────────────────┬───────────────────────────────────────────┘
                                     │
┌────────────────────────────────────┼───────────────────────────────────────────┐
│                          DATA SOURCE (External)                               │
│                              ┌─────▼─────┐                                     │
│                              │  MFAPI.IN │                                     │
│                              │   API     │                                     │
│                              └───────────┘                                     │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## System Components

### 1. Data Ingestion Layer (ETL)
- **MFAPI Client**: Fetches scheme list and NAV data from api.mfapi.in
- **ThreadPool Executor**: Parallel processing for high-speed data fetching
- **Data Validator**: Validates incoming data quality
- **ETL Scheduler**: Cron-based scheduling for daily updates

### 2. Data Storage Layer
- **SQLite Database**: Local storage for MF data
- **Tables**:
  - `schemes`: Scheme master data
  - `nav_history`: Daily NAV records
  - `categories`: Category definitions
  - `fund_categories`: Fund-to-category mapping
  - `rankings`: Computed rankings
  - `sip_investments`: SIP records

### 3. Analytics Engine
- **Rolling Returns Calculator**: Computes returns across time periods
- **Risk Analytics**: Volatility, Sharpe ratio, drawdown
- **Category Performance**: Aggregated category metrics

### 4. Classification Engine
- **Rule-based Classifier**: Industry-standard category classification
- **Categories**:
  - EQUITY: Large Cap, Mid Cap, Small Cap, Multi Cap, Flexi Cap, ELSS, Sectoral
  - DEBT: Liquid, Ultra Short, Short Duration, Corporate Bond, Gilt
  - HYBRID: Aggressive Hybrid, Balanced Advantage

### 5. Ranking Engine
- **Composite Score Algorithm**: Combines multiple factors
- **Categories**: Returns, Risk, Consistency, Category-adjusted
- **Ranking Tables**: Pre-computed for fast API responses

### 6. SIP Engine
- **SIP Calculator**: Calculates returns for periodic investments
- **XIRR Engine**: Handles irregular investment flows
- **Milestone Analytics**: Returns at various investment horizons

### 7. API Layer
- **REST Endpoints**: 
  - `/api/schemes` - List all schemes
  - `/api/schemes/{code}` - Scheme details
  - `/api/nav/{code}` - NAV history
  - `/api/categories` - Category list
  - `/api/rankings` - Fund rankings
  - `/api/sip/calculate` - SIP calculations
  - `/api/analytics/{code}` - Analytics data

## Data Flow

1. **Daily Update Flow**:
   ```
   MFAPI → ETL Script → ThreadPool → SQLite DB → Analytics Update
   ```

2. **Query Flow**:
   ```
   React UI → REST API → Analytics Engine → SQLite → Response
   ```

3. **Ranking Flow**:
   ```
   NAV Data → Rolling Returns → Classification → Scoring → Rankings Table
   ```

## Technology Stack
- **Frontend**: React.js
- **Backend**: Python (Flask/FastAPI)
- **Database**: SQLite
- **API Integration**: MFAPI.in
- **Concurrency**: ThreadPoolExecutor
- **Scheduling**: APScheduler (production ETL)
