# MF fund recommendation engine task checklist and design notes

**Session ID:** ses_372039935ffezOtB0vyVZ6t7i0
**Created:** 2/24/2026, 10:20:54 AM
**Updated:** 2/24/2026, 10:22:28 AM

---

## User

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

---

## Assistant (Build · big-pickle · 17.2s)

_Thinking:_

The user wants to build an MF (Mutual Fund) recommendation engine with:
- Tech stack: React, Python, SQLite
- APIs for frontend-backend communication
- Data from MFAPI.in
- ThreadPoolExecutor for speed
- Fund category classification
- Rolling returns calculator
- Production ETL script
- Analytics queries
- SIP return engine
- Mutual fund ranking system

They want me to create:
1. tasks.md - checklist format
2. design.md - architecture diagram
3. requirement.md - with this prompt

Let me create these files. First, I need to check the current directory structure.

**Tool: bash**

**Input:**
```json
{
  "command": "ls -la",
  "description": "List current directory contents"
}
```

**Output:**
```
total 0
drwxr-xr-x   2 alokk  staff    64 Feb 24 10:14 .
drwxr-xr-x  39 alokk  staff  1248 Feb 24 10:14 ..

```

---

## Assistant (Build · big-pickle · 13.4s)

_Thinking:_

The directory is empty. Let me create the three markdown files as requested.

**Tool: write**

**Input:**
```json
{
  "content": "# MF Recommendation Engine - Task List\n\n## Phase 1: Project Setup & Infrastructure\n- [ ] Initialize React frontend project\n- [ ] Initialize Python backend project\n- [ ] Set up SQLite database schema\n- [ ] Configure API communication layer (REST API)\n\n## Phase 2: Data Ingestion (ETL Pipeline)\n- [ ] Create Python ETL script for fetching all MF schemes from MFAPI\n- [ ] Implement ThreadPoolExecutor for parallel API calls\n- [ ] Build historical NAV fetcher for each scheme\n- [ ] Implement data validation and error handling\n- [ ] Create production ETL script with scheduling capability\n- [ ] Set up database migrations and schema management\n\n## Phase 3: Fund Category Classification\n- [ ] Implement EQUITY classification logic:\n  - [ ] Large Cap detection\n  - [ ] Mid Cap detection\n  - [ ] Small Cap detection\n  - [ ] Multi Cap detection\n  - [ ] Flexi Cap detection\n  - [ ] ELSS detection\n  - [ ] Sectoral detection\n- [ ] Implement DEBT classification logic:\n  - [ ] Liquid Fund detection\n  - [ ] Ultra Short Duration detection\n  - [ ] Short Duration detection\n  - [ ] Corporate Bond detection\n  - [ ] Gilt Fund detection\n- [ ] Implement HYBRID classification logic:\n  - [ ] Aggressive Hybrid detection\n  - [ ] Balanced Advantage detection\n\n## Phase 4: Analytics Engine\n- [ ] Implement rolling returns calculator (1M, 3M, 6M, 1Y, 2Y, 3Y, 5Y)\n- [ ] Create analytics SQL queries:\n  - [ ] Top performers by category\n  - [ ] Risk-adjusted returns (Sharpe ratio)\n  - [ ] Volatility calculations\n  - [ ] Drawdown analysis\n  - [ ] Category-wise performance comparison\n- [ ] Build research dashboard queries\n\n## Phase 5: SIP Return Engine\n- [ ] Implement SIP return calculator\n- [ ] Add XIRR calculation for irregular investments\n- [ ] Build SIP performance analytics\n- [ ] Create milestone-based return calculations\n\n## Phase 6: Mutual Fund Ranking System\n- [ ] Design ranking algorithm (composite score)\n  - [ ] Returns score\n  - [ ] Risk score\n  - [ ] Consistency score\n  - [ ] Category-adjusted score\n- [ ] Implement ranking by category\n- [ ] Implement ranking by time period\n- [ ] Create watchlist and comparison features\n\n## Phase 7: Frontend Development\n- [ ] Build MF listing page with filters\n- [ ] Create fund detail page\n- [ ] Implement category-wise views\n- [ ] Build ranking dashboard\n- [ ] Create SIP calculator UI\n- [ ] Implement analytics visualization\n\n## Phase 8: Testing & Production\n- [ ] Write unit tests for backend\n- [ ] Write unit tests for frontend\n- [ ] API integration testing\n- [ ] Performance testing\n- [ ] Production deployment setup\n- [ ] Monitoring and logging setup\n",
  "filePath": "/Users/alokk/EmployDEX/Applications/mf-engine/tasks.md"
}
```

**Output:**
```
Wrote file successfully.
```

---

## Assistant (Build · big-pickle · 33.1s)

_Thinking:_

Now I'll create design.md with architecture diagram.

**Tool: write**

**Input:**
```json
{
  "content": "# MF Recommendation Engine - Design Document\n\n## Architecture Diagram\n\n```\n┌─────────────────────────────────────────────────────────────────────────────────┐\n│                              FRONTEND (React)                                   │\n│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │\n│  │   Dashboard │  │  Fund List  │  │   Ranking   │  │   SIP Calculator   │   │\n│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘   │\n│         │                │                │                    │             │\n│         └────────────────┴────────────────┴────────────────────┘             │\n│                                    │                                           │\n│                              ┌─────▼─────┐                                     │\n│                              │   REST   │                                     │\n│                              │    API   │                                     │\n│                              └─────┬─────┘                                     │\n└────────────────────────────────────┼───────────────────────────────────────────┘\n                                     │\n┌────────────────────────────────────┼───────────────────────────────────────────┐\n│                              BACKEND (Python)                                  │\n│                              ┌─────▼─────┐                                     │\n│                              │   Flask   │                                     │\n│                              │  / FastAPI│                                     │\n│                              └─────┬─────┘                                     │\n│         ┌─────────────────────────┼─────────────────────────┐                 │\n│         │                         │                         │                 │\n│  ┌──────▼──────┐          ┌───────▼───────┐        ┌───────▼───────┐         │\n│  │ Analytics   │          │    Ranking    │        │    SIP        │         │\n│  │   Engine    │          │    Engine     │        │   Engine      │         │\n│  └──────┬──────┘          └───────────────┘        └───────────────┘         │\n│         │                                                                   │\n│  ┌──────▼──────┐          ┌─────────────────────────────────────┐            │\n│  │  Category  │          │          Classification Engine        │            │\n│  │ Classifier │          │  (Equity | Debt | Hybrid)             │            │\n│  └────────────┘          └─────────────────────────────────────┘            │\n└────────────────────────────────────┼───────────────────────────────────────────┘\n                                     │\n┌────────────────────────────────────┼───────────────────────────────────────────┐\n│                           DATA LAYER (SQLite)                                  │\n│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │\n│  │   schemes   │  │    nav      │  │  category   │  │   rankings         │   │\n│  │    table    │  │   history   │  │  mapping    │  │     table          │   │\n│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────────┘   │\n└────────────────────────────────────┬───────────────────────────────────────────┘\n                                     │\n┌────────────────────────────────────┼───────────────────────────────────────────┐\n│                          DATA SOURCE (External)                               │\n│                              ┌─────▼─────┐                                     │\n│                              │  MFAPI.IN │                                     │\n│                              │   API     │                                     │\n│                              └───────────┘                                     │\n└─────────────────────────────────────────────────────────────────────────────────┘\n```\n\n## System Components\n\n### 1. Data Ingestion Layer (ETL)\n- **MFAPI Client**: Fetches scheme list and NAV data from api.mfapi.in\n- **ThreadPool Executor**: Parallel processing for high-speed data fetching\n- **Data Validator**: Validates incoming data quality\n- **ETL Scheduler**: Cron-based scheduling for daily updates\n\n### 2. Data Storage Layer\n- **SQLite Database**: Local storage for MF data\n- **Tables**:\n  - `schemes`: Scheme master data\n  - `nav_history`: Daily NAV records\n  - `categories`: Category definitions\n  - `fund_categories`: Fund-to-category mapping\n  - `rankings`: Computed rankings\n  - `sip_investments`: SIP records\n\n### 3. Analytics Engine\n- **Rolling Returns Calculator**: Computes returns across time periods\n- **Risk Analytics**: Volatility, Sharpe ratio, drawdown\n- **Category Performance**: Aggregated category metrics\n\n### 4. Classification Engine\n- **Rule-based Classifier**: Industry-standard category classification\n- **Categories**:\n  - EQUITY: Large Cap, Mid Cap, Small Cap, Multi Cap, Flexi Cap, ELSS, Sectoral\n  - DEBT: Liquid, Ultra Short, Short Duration, Corporate Bond, Gilt\n  - HYBRID: Aggressive Hybrid, Balanced Advantage\n\n### 5. Ranking Engine\n- **Composite Score Algorithm**: Combines multiple factors\n- **Categories**: Returns, Risk, Consistency, Category-adjusted\n- **Ranking Tables**: Pre-computed for fast API responses\n\n### 6. SIP Engine\n- **SIP Calculator**: Calculates returns for periodic investments\n- **XIRR Engine**: Handles irregular investment flows\n- **Milestone Analytics**: Returns at various investment horizons\n\n### 7. API Layer\n- **REST Endpoints**: \n  - `/api/schemes` - List all schemes\n  - `/api/schemes/{code}` - Scheme details\n  - `/api/nav/{code}` - NAV history\n  - `/api/categories` - Category list\n  - `/api/rankings` - Fund rankings\n  - `/api/sip/calculate` - SIP calculations\n  - `/api/analytics/{code}` - Analytics data\n\n## Data Flow\n\n1. **Daily Update Flow**:\n   ```\n   MFAPI → ETL Script → ThreadPool → SQLite DB → Analytics Update\n   ```\n\n2. **Query Flow**:\n   ```\n   React UI → REST API → Analytics Engine → SQLite → Response\n   ```\n\n3. **Ranking Flow**:\n   ```\n   NAV Data → Rolling Returns → Classification → Scoring → Rankings Table\n   ```\n\n## Technology Stack\n- **Frontend**: React.js\n- **Backend**: Python (Flask/FastAPI)\n- **Database**: SQLite\n- **API Integration**: MFAPI.in\n- **Concurrency**: ThreadPoolExecutor\n- **Scheduling**: APScheduler (production ETL)\n",
  "filePath": "/Users/alokk/EmployDEX/Applications/mf-engine/design.md"
}
```

**Output:**
```
Wrote file successfully.
```

---

## Assistant (Build · big-pickle · 25.6s)

_Thinking:_

Now I'll create requirement.md with this prompt.

**Tool: write**

**Input:**
```json
{
  "content": "# MF Recommendation Engine - Requirements\n\n## Project Overview\nBuild a Mutual Fund (MF) recommendation engine with React frontend, Python backend, and SQLite database. The system should fetch daily close prices of all mutual funds in India using MFAPI.in and provide analytics, rankings, and SIP calculations.\n\n## Data Sources\n- **Scheme List**: https://api.mfapi.in\n- **Historical NAV**: https://api.mfapi.in/mf/{scheme_code}\n\n## Technology Stack\n- **Frontend**: React\n- **Backend**: Python\n- **Database**: SQLite\n- **API Communication**: REST APIs\n\n## Data Flow\n```\nMFAPI → Python ETL → SQLite DB → Analytics / Research / Dashboards\n```\n\n## Core Features\n\n### 1. Data Ingestion\n- Fetch all mutual fund schemes from MFAPI.in\n- Fetch historical NAV data for each scheme\n- Use ThreadPoolExecutor for parallel processing to speed up data fetching\n- Implement production-ready ETL script with scheduling\n\n### 2. Fund Category Classification\nClassification Logic (Industry Standard):\n\n**EQUITY**\n- Large Cap\n- Mid Cap\n- Small Cap\n- Multi Cap\n- Flexi Cap\n- ELSS\n- Sectoral\n\n**DEBT**\n- Liquid\n- Ultra Short\n- Short Duration\n- Corporate Bond\n- Gilt\n- HYBRID (for completeness)\n\n**HYBRID**\n- Aggressive Hybrid\n- Balanced Advantage\n\n### 3. Rolling Returns Calculator\n- Calculate rolling returns for periods: 1M, 3M, 6M, 1Y, 2Y, 3Y, 5Y\n- Support both absolute and annualized returns\n\n### 4. Analytics Queries\n- Top performers by category\n- Risk-adjusted returns (Sharpe ratio)\n- Volatility calculations\n- Category-wise performance comparison\n\n### 5. SIP Return Engine\n- Calculate returns for Systematic Investment Plans\n- Support XIRR calculation for irregular investments\n\n### 6. Mutual Fund Ranking System\n- Composite ranking based on:\n  - Returns performance\n  - Risk metrics\n  - Consistency\n  - Category-adjusted scores\n\n## Original Prompt\n```\nI want to build an MF recommendation engine. The technology stack is react, python , sqlite. Interaction between frontend and backend should use apis. get daily close price of all the mutual funds in india.use https://api.mfapi.in. for historical nav use https://api.mfapi.in/mf/{scheme_code}. data flow MFAPI → Python ETL → MySQL DB → Analytics / Research / Dashboards. Use ThreadPoolExecutor to speed up.implement Fund category classification\n• Rolling returns calculator. add fund category classification, production ETL script , analytics queries , SIP return engine and mutual fund ranking system. category classification Classification Logic (Industry Standard)\nEQUITY\n\nLarge Cap\n\nMid Cap\n\nSmall Cap\n\nMulti Cap\n\nFlexi Cap\n\nELSS\n\nSectoral\n\nDEBT\n\nLiquid\n\nUltra Short\n\nShort Duration\n\nCorporate Bond\n\nGilt\n\nHYBRID\n\nAggressive Hybrid\n\nBalanced Advantage create a list of tasks to implement the project in checklist format in a file tasks.md . Create design.md and update it with architecture diagram. Create requirement.md and add this prompt to it. DO NOT write any code at this time\n```\n\n## Deliverables\n1. tasks.md - Comprehensive task checklist\n2. design.md - Architecture diagram and system design\n3. requirement.md - This requirements document\n\n## Notes\n- Database is SQLite (not MySQL as originally mentioned in prompt)\n- Use industry-standard classification logic for fund categories\n- Prioritize performance with ThreadPoolExecutor\n- Production ETL should support scheduled daily updates\n",
  "filePath": "/Users/alokk/EmployDEX/Applications/mf-engine/requirement.md"
}
```

**Output:**
```
Wrote file successfully.
```

---

## Assistant (Build · big-pickle · 3.9s)

_Thinking:_

All three files have been created successfully. Let me confirm to the user what was created.

Created three files:
- **tasks.md** - 8-phase checklist with 40+ tasks covering ETL, classification, analytics, SIP engine, ranking system, and frontend
- **design.md** - Architecture diagram showing data flow from MFAPI → React frontend with all system components
- **requirement.md** - Requirements document with original prompt and feature specifications

Note: I used SQLite as specified in your first sentence (not MySQL from the data flow section).

---

