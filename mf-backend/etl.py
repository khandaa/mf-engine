import requests
import sqlite3
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
import time

MF_API_BASE = 'https://api.mfapi.in'
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'data', 'mf_data.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def fetch_all_schemes():
    response = requests.get(f'{MF_API_BASE}/mf')
    if response.status_code == 200:
        return response.json()
    return []

def fetch_nav_history(scheme_code, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.get(f'{MF_API_BASE}/mf/{scheme_code}', timeout=10)
            if response.status_code == 200:
                data = response.json()
                return {
                    'scheme_code': scheme_code,
                    'meta': data.get('meta', {}),
                    'data': data.get('data', [])
                }
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(1)
            continue
    return None

def process_scheme_data(result):
    if not result:
        return None
    
    scheme_code = result['scheme_code']
    data = result['data']
    
    if not data or len(data) < 2:
        return None
    
    nav_records = []
    for record in data:
        try:
            nav_records.append((
                scheme_code,
                record.get('date'),
                float(record.get('nav', 0)),
                float(record.get('repurchase_price', 0)) if record.get('repurchase_price') else None,
                float(record.get('sale_price', 0)) if record.get('sale_price') else None
            ))
        except (ValueError, TypeError):
            continue
    
    return nav_records

def save_schemes_to_db(schemes):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    for scheme in schemes:
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO schemes 
                (scheme_code, scheme_name, scheme_type, scheme_category, fund_house, plan, status, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                scheme.get('schemeCode'),
                scheme.get('schemeName'),
                scheme.get('schemeType'),
                scheme.get('schemeCategory'),
                scheme.get('fundHouse'),
                scheme.get('plan'),
                scheme.get('status'),
                datetime.now().isoformat()
            ))
        except Exception as e:
            print(f"Error saving scheme {scheme.get('schemeCode')}: {e}")
    
    conn.commit()
    conn.close()

def save_nav_to_db(nav_records):
    if not nav_records:
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.executemany('''
        INSERT OR REPLACE INTO nav_history 
        (scheme_code, nav_date, nav, repurchase_price, sale_price)
        VALUES (?, ?, ?, ?, ?)
    ''', nav_records)
    
    conn.commit()
    conn.close()

def update_scheme_metadata(scheme_code, meta):
    if not meta:
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE schemes SET 
            fund_house = ?,
            scheme_type = ?,
            scheme_category = ?,
            scheme_name = ?
        WHERE scheme_code = ?
    ''', (
        meta.get('fund_house'),
        meta.get('scheme_type'),
        meta.get('scheme_category'),
        meta.get('scheme_name'),
        str(scheme_code)
    ))
    
    conn.commit()
    conn.close()

def run_etl_full():
    print("Starting full ETL process...")
    print("Fetching all schemes from MFAPI...")
    schemes = fetch_all_schemes()
    print(f"Found {len(schemes)} schemes")
    
    print("Saving schemes to database...")
    save_schemes_to_db(schemes)
    
    print("Fetching NAV history for all schemes (parallel)...")
    scheme_codes = [s.get('schemeCode') for s in schemes if s.get('schemeCode')]
    
    limited_codes = scheme_codes[:500]
    print(f"Processing limited batch of {len(limited_codes)} schemes...")
    
    total_saved = 0
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(fetch_nav_history, code): code for code in limited_codes}
        
        for future in as_completed(futures):
            result = future.result()
            if result:
                if result.get('meta'):
                    update_scheme_metadata(result['scheme_code'], result['meta'])
                
                nav_records = process_scheme_data(result)
                if nav_records:
                    save_nav_to_db(nav_records)
                    total_saved += len(nav_records)
    
    print(f"ETL complete. Saved {total_saved} NAV records")

def run_etl_incremental():
    print("Running incremental ETL...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT scheme_code FROM schemes')
    scheme_codes = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    print(f"Updating NAV for {len(scheme_codes)} schemes...")
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(fetch_nav_history, code): code for code in scheme_codes}
        
        for future in as_completed(futures):
            result = future.result()
            if result:
                nav_records = process_scheme_data(result)
                if nav_records:
                    save_nav_to_db(nav_records)
    
    print("Incremental ETL complete")

if __name__ == '__main__':
    import sys
    
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS schemes (
            scheme_code TEXT PRIMARY KEY,
            scheme_name TEXT NOT NULL,
            scheme_type TEXT,
            scheme_category TEXT,
            fund_house TEXT,
            plan TEXT,
            status TEXT,
            last_updated TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS nav_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheme_code TEXT NOT NULL,
            nav_date TEXT NOT NULL,
            nav REAL NOT NULL,
            repurchase_price REAL,
            sale_price REAL,
            UNIQUE(scheme_code, nav_date),
            FOREIGN KEY (scheme_code) REFERENCES schemes(scheme_code)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT UNIQUE NOT NULL,
            category_type TEXT NOT NULL,
            description TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheme_code TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            sub_category TEXT,
            FOREIGN KEY (scheme_code) REFERENCES schemes(scheme_code),
            FOREIGN KEY (category_id) REFERENCES categories(id),
            UNIQUE(scheme_code, category_id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rankings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheme_code TEXT NOT NULL,
            period TEXT NOT NULL,
            rank INTEGER NOT NULL,
            score REAL,
            returns_1m REAL,
            returns_3m REAL,
            returns_6m REAL,
            returns_1y REAL,
            returns_2y REAL,
            returns_3y REAL,
            returns_5y REAL,
            volatility REAL,
            sharpe_ratio REAL,
            FOREIGN KEY (scheme_code) REFERENCES schemes(scheme_code),
            UNIQUE(scheme_code, period)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sip_investments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheme_code TEXT NOT NULL,
            investment_date TEXT NOT NULL,
            amount REAL NOT NULL,
            units REAL,
            nav REAL,
            FOREIGN KEY (scheme_code) REFERENCES schemes(scheme_code)
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_nav_date ON nav_history(nav_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_scheme_code ON nav_history(scheme_code)')
    
    default_categories = [
        ('Large Cap', 'EQUITY', 'Large Cap Equity Funds'),
        ('Mid Cap', 'EQUITY', 'Mid Cap Equity Funds'),
        ('Small Cap', 'EQUITY', 'Small Cap Equity Funds'),
        ('Multi Cap', 'EQUITY', 'Multi Cap Equity Funds'),
        ('Flexi Cap', 'EQUITY', 'Flexi Cap Equity Funds'),
        ('ELSS', 'EQUITY', 'Equity Linked Savings Scheme'),
        ('Sectoral', 'EQUITY', 'Sectoral/Thematic Funds'),
        ('Liquid', 'DEBT', 'Liquid Funds'),
        ('Ultra Short', 'DEBT', 'Ultra Short Duration Funds'),
        ('Short Duration', 'DEBT', 'Short Duration Funds'),
        ('Corporate Bond', 'DEBT', 'Corporate Bond Funds'),
        ('Gilt', 'DEBT', 'Gilt Funds'),
        ('Aggressive Hybrid', 'HYBRID', 'Aggressive Hybrid Funds'),
        ('Balanced Advantage', 'HYBRID', 'Balanced Advantage Funds'),
    ]
    
    cursor.executemany(
        'INSERT OR IGNORE INTO categories (category_name, category_type, description) VALUES (?, ?, ?)',
        default_categories
    )
    
    conn.commit()
    conn.close()
    
    if len(sys.argv) > 1 and sys.argv[1] == 'full':
        run_etl_full()
    else:
        run_etl_incremental()
