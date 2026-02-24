# MF Recommendation Engine - Requirements

## Project Overview
Build a Mutual Fund (MF) recommendation engine with React frontend, Python backend, and SQLite database. The system should fetch daily close prices of all mutual funds in India using MFAPI.in and provide analytics, rankings, and SIP calculations.

## Data Sources
- **Scheme List**: https://api.mfapi.in
- **Historical NAV**: https://api.mfapi.in/mf/{scheme_code}

## Technology Stack
- **Frontend**: React
- **Backend**: Python
- **Database**: SQLite
- **API Communication**: REST APIs

## Data Flow
```
MFAPI → Python ETL → SQLite DB → Analytics / Research / Dashboards
```

## Core Features

### 1. Data Ingestion
- Fetch all mutual fund schemes from MFAPI.in
- Fetch historical NAV data for each scheme
- Use ThreadPoolExecutor for parallel processing to speed up data fetching
- Implement production-ready ETL script with scheduling

### 2. Fund Category Classification
Classification Logic (Industry Standard):

**EQUITY**
- Large Cap
- Mid Cap
- Small Cap
- Multi Cap
- Flexi Cap
- ELSS
- Sectoral

**DEBT**
- Liquid
- Ultra Short
- Short Duration
- Corporate Bond
- Gilt
- HYBRID (for completeness)

**HYBRID**
- Aggressive Hybrid
- Balanced Advantage

### 3. Rolling Returns Calculator
- Calculate rolling returns for periods: 1M, 3M, 6M, 1Y, 2Y, 3Y, 5Y
- Support both absolute and annualized returns

### 4. Analytics Queries
- Top performers by category
- Risk-adjusted returns (Sharpe ratio)
- Volatility calculations
- Category-wise performance comparison

### 5. SIP Return Engine
- Calculate returns for Systematic Investment Plans
- Support XIRR calculation for irregular investments

### 6. Mutual Fund Ranking System
- Composite ranking based on:
  - Returns performance
  - Risk metrics
  - Consistency
  - Category-adjusted scores

## Original Prompt
```
I want to build an MF recommendation engine. The technology stack is react, python , sqlite. Interaction between frontend and backend should use apis. get daily close price of all the mutual funds in india.use https://api.mfapi.in. for historical nav use https://api.mfapi.in/mf/{scheme_code}. data flow MFAPI → Python ETL → MySQL DB → Analytics / Research / Dashboards. Use ThreadPoolExecutor to speed up.implement Fund category classification
• Rolling returns calculator. add fund category classification, production ETL script , analytics queries , SIP return engine and mutual fund ranking system. category classification Classification Logic (Industry Standard)
EQUITY

Large Cap

Mid Cap

Small Cap

Multi Cap

Flexi Cap

ELSS

Sectoral

DEBT

Liquid

Ultra Short

Short Duration

Corporate Bond

Gilt

HYBRID

Aggressive Hybrid

Balanced Advantage create a list of tasks to implement the project in checklist format in a file tasks.md . Create design.md and update it with architecture diagram. Create requirement.md and add this prompt to it. DO NOT write any code at this time
```

## Deliverables
1. tasks.md - Comprehensive task checklist
2. design.md - Architecture diagram and system design
3. requirement.md - This requirements document

## Notes
- Database is SQLite (not MySQL as originally mentioned in prompt)
- Use industry-standard classification logic for fund categories
- Prioritize performance with ThreadPoolExecutor
- Production ETL should support scheduled daily updates
