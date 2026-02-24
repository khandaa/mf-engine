from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'data', 'mf_data.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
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
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS watchlist_funds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            watchlist_id INTEGER NOT NULL,
            scheme_code TEXT NOT NULL,
            added_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (watchlist_id) REFERENCES watchlist(id),
            FOREIGN KEY (scheme_code) REFERENCES schemes(scheme_code),
            UNIQUE(watchlist_id, scheme_code)
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_nav_date ON nav_history(nav_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_scheme_code ON nav_history(scheme_code)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_rankings_period ON rankings(period)')
    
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

@app.route('/api/schemes', methods=['GET'])
def get_schemes():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    category = request.args.get('category')
    fund_type = request.args.get('type')
    search = request.args.get('search')
    limit = request.args.get('limit', 100)
    
    query = 'SELECT * FROM schemes WHERE 1=1'
    params = []
    
    if category:
        query += ''' AND scheme_code IN (
            SELECT fc.scheme_code FROM fund_categories fc
            JOIN categories c ON fc.category_id = c.id
            WHERE c.category_name = ?
        )'''
        params.append(category)
    
    if fund_type:
        query += ' AND fund_type = ?'
        params.append(fund_type)
    
    if search:
        query += ' AND scheme_name LIKE ?'
        params.append(f'%{search}%')
    
    query += f' LIMIT {limit}'
    
    cursor.execute(query, params)
    schemes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(schemes)

@app.route('/api/schemes/<scheme_code>', methods=['GET'])
def get_scheme(scheme_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM schemes WHERE scheme_code = ?', (scheme_code,))
    scheme = cursor.fetchone()
    conn.close()
    if scheme:
        return jsonify(dict(scheme))
    return jsonify({'error': 'Scheme not found'}), 404

@app.route('/api/nav/<scheme_code>', methods=['GET'])
def get_nav(scheme_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    limit = request.args.get('limit', 365)
    cursor.execute(
        'SELECT * FROM nav_history WHERE scheme_code = ? ORDER BY nav_date DESC LIMIT ?',
        (scheme_code, limit)
    )
    nav_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(nav_data)

@app.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM categories')
    categories = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(categories)

@app.route('/api/categories/<category_name>/funds', methods=['GET'])
def get_funds_by_category(category_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT s.*, c.category_name
        FROM schemes s
        JOIN fund_categories fc ON s.scheme_code = fc.scheme_code
        JOIN categories c ON fc.category_id = c.id
        WHERE c.category_name = ?
        LIMIT 50
    ''', (category_name,))
    
    funds = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(funds)

@app.route('/api/rankings', methods=['GET'])
def get_rankings():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    period = request.args.get('period', '1Y')
    category = request.args.get('category')
    limit = request.args.get('limit', 50)
    
    query = '''
        SELECT r.*, s.scheme_name 
        FROM rankings r
        JOIN schemes s ON r.scheme_code = s.scheme_code
        WHERE r.period = ?
    '''
    params = [period]
    
    if category:
        query += ''' AND r.scheme_code IN (
            SELECT fc.scheme_code FROM fund_categories fc
            JOIN categories c ON fc.category_id = c.id
            WHERE c.category_name = ?
        )'''
        params.append(category)
    
    query += f' ORDER BY r.rank LIMIT {limit}'
    
    cursor.execute(query, params)
    rankings = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(rankings)

@app.route('/api/rankings/<scheme_code>', methods=['GET'])
def get_fund_rank(scheme_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    period = request.args.get('period', '1Y')
    
    cursor.execute('''
        SELECT r.*, s.scheme_name
        FROM rankings r
        JOIN schemes s ON r.scheme_code = s.scheme_code
        WHERE r.scheme_code = ? AND r.period = ?
    ''', (scheme_code, period))
    
    rank = cursor.fetchone()
    conn.close()
    
    if rank:
        return jsonify(dict(rank))
    return jsonify({'error': 'Ranking not found'}), 404

@app.route('/api/analytics/<scheme_code>', methods=['GET'])
def get_analytics(scheme_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT nav_date, nav FROM nav_history 
        WHERE scheme_code = ?
        ORDER BY nav_date DESC
        LIMIT 2000
    ''', (scheme_code,))
    
    nav_data = [dict(row) for row in cursor.fetchall()]
    
    if not nav_data:
        return jsonify({'error': 'No data available'}), 404
    
    returns = calculate_rolling_returns(nav_data)
    volatility = calculate_volatility(nav_data)
    sharpe = calculate_sharpe_ratio(nav_data)
    max_dd = calculate_max_drawdown(nav_data)
    
    cursor.execute('''
        SELECT category_name, category_type 
        FROM categories c
        JOIN fund_categories fc ON c.id = fc.category_id
        WHERE fc.scheme_code = ?
    ''', (scheme_code,))
    categories = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        'scheme_code': scheme_code,
        'categories': categories,
        'returns': returns,
        'volatility': volatility,
        'sharpe_ratio': sharpe,
        'max_drawdown': max_dd
    })

def calculate_rolling_returns(nav_data):
    if len(nav_data) < 2:
        return {}
    
    returns = {}
    periods = {'1M': 30, '3M': 90, '6M': 180, '1Y': 365, '2Y': 730, '3Y': 1095, '5Y': 1825}
    
    for period_name, days in periods.items():
        if len(nav_data) > days:
            current_nav = nav_data[0]['nav']
            past_nav = nav_data[days]['nav']
            if past_nav and past_nav > 0:
                returns[period_name] = round(((current_nav - past_nav) / past_nav) * 100, 2)
    
    return returns

def calculate_volatility(nav_data):
    if len(nav_data) < 2:
        return None
    
    returns = []
    for i in range(1, min(len(nav_data), 365)):
        prev = nav_data[i-1]['nav']
        curr = nav_data[i]['nav']
        if prev and curr and prev > 0:
            returns.append((curr - prev) / prev)
    
    if not returns:
        return None
    
    import math
    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / len(returns)
    std_dev = math.sqrt(variance)
    annual_vol = std_dev * math.sqrt(252) * 100
    
    return round(annual_vol, 2)

def calculate_sharpe_ratio(nav_data, risk_free_rate=0.07):
    if len(nav_data) < 30:
        return None
    
    returns = []
    for i in range(1, len(nav_data)):
        prev = nav_data[i-1]['nav']
        curr = nav_data[i]['nav']
        if prev and curr and prev > 0:
            returns.append((curr - prev) / prev)
    
    if not returns:
        return None
    
    import math
    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / len(returns)
    std_dev = math.sqrt(variance)
    
    if std_dev == 0:
        return None
    
    annual_return = mean * 252
    annual_std = std_dev * math.sqrt(252)
    sharpe = (annual_return - risk_free_rate) / annual_std
    
    return round(sharpe, 2)

def calculate_max_drawdown(nav_data):
    if len(nav_data) < 2:
        return None
    
    peak = nav_data[0]['nav']
    max_dd = 0
    
    for record in nav_data:
        if record['nav'] > peak:
            peak = record['nav']
        
        dd = (peak - record['nav']) / peak * 100 if peak > 0 else 0
        if dd > max_dd:
            max_dd = dd
    
    return round(max_dd, 2)

@app.route('/api/analytics/category-performance', methods=['GET'])
def get_category_performance():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT c.category_name, c.category_type,
               COUNT(fc.scheme_code) as fund_count,
               AVG(r.returns_1y) as avg_1y_return,
               AVG(r.returns_3y) as avg_3y_return,
               AVG(r.volatility) as avg_volatility,
               AVG(r.sharpe_ratio) as avg_sharpe
        FROM categories c
        LEFT JOIN fund_categories fc ON c.id = fc.category_id
        LEFT JOIN rankings r ON fc.scheme_code = r.scheme_code AND r.period = '1Y'
        GROUP BY c.id
        ORDER BY c.category_type, c.category_name
    ''')
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify(results)

@app.route('/api/sip/calculate', methods=['POST'])
def calculate_sip():
    data = request.json
    scheme_code = data.get('scheme_code')
    monthly_investment = data.get('monthly_investment', 1000)
    duration_years = data.get('duration_years', 1)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT nav_date, nav FROM nav_history 
        WHERE scheme_code = ?
        ORDER BY nav_date DESC
        LIMIT ?
    ''', (scheme_code, duration_years * 12 + 10))
    
    nav_data = list(reversed([dict(row) for row in cursor.fetchall()]))
    conn.close()
    
    if len(nav_data) < 2:
        return jsonify({'error': 'Insufficient data for calculation'}), 400
    
    total_invested = 0
    total_units = 0
    
    for record in nav_data:
        total_invested += monthly_investment
        total_units += monthly_investment / record['nav']
    
    current_value = total_units * nav_data[-1]['nav']
    absolute_return = current_value - total_invested
    percent_return = (absolute_return / total_invested) * 100
    
    return jsonify({
        'scheme_code': scheme_code,
        'total_invested': round(total_invested, 2),
        'current_value': round(current_value, 2),
        'total_units': round(total_units, 4),
        'absolute_return': round(absolute_return, 2),
        'percent_return': round(percent_return, 2)
    })

@app.route('/api/sip/compare', methods=['POST'])
def compare_sip():
    data = request.json
    scheme_codes = data.get('scheme_codes', [])
    monthly_investment = data.get('monthly_investment', 1000)
    duration_years = data.get('duration_years', 1)
    
    results = []
    
    for scheme_code in scheme_codes:
        result = calculate_sip_simple(scheme_code, monthly_investment, duration_years)
        if result:
            results.append(result)
    
    results.sort(key=lambda x: x.get('percent_return', 0), reverse=True)
    
    for i, result in enumerate(results):
        result['rank'] = i + 1
    
    return jsonify(results)

def calculate_sip_simple(scheme_code, monthly_investment, duration_years):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT nav_date, nav FROM nav_history 
        WHERE scheme_code = ?
        ORDER BY nav_date DESC
        LIMIT ?
    ''', (scheme_code, duration_years * 12 + 10))
    
    nav_data = list(reversed([dict(row) for row in cursor.fetchall()]))
    conn.close()
    
    if len(nav_data) < 2:
        return None
    
    total_invested = 0
    total_units = 0
    
    for record in nav_data:
        total_invested += monthly_investment
        total_units += monthly_investment / record['nav']
    
    current_value = total_units * nav_data[-1]['nav']
    absolute_return = current_value - total_invested
    percent_return = (absolute_return / total_invested) * 100
    
    return {
        'scheme_code': scheme_code,
        'total_invested': round(total_invested, 2),
        'current_value': round(current_value, 2),
        'percent_return': round(percent_return, 2)
    }

@app.route('/api/watchlists', methods=['GET'])
def get_watchlists():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM watchlist ORDER BY created_at DESC')
    watchlists = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(watchlists)

@app.route('/api/watchlists', methods=['POST'])
def create_watchlist():
    data = request.json
    name = data.get('name', 'My Watchlist')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO watchlist (name) VALUES (?)', (name,))
    watchlist_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'id': watchlist_id, 'name': name})

@app.route('/api/watchlists/<int:watchlist_id>', methods=['DELETE'])
def delete_watchlist(watchlist_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM watchlist_funds WHERE watchlist_id = ?', (watchlist_id,))
    cursor.execute('DELETE FROM watchlist WHERE id = ?', (watchlist_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/watchlists/<int:watchlist_id>/funds', methods=['GET'])
def get_watchlist_funds(watchlist_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT s.*, wf.added_at, r.rank, r.score, r.returns_1y, r.returns_3m, r.returns_1m
        FROM watchlist_funds wf
        JOIN schemes s ON wf.scheme_code = s.scheme_code
        LEFT JOIN rankings r ON s.scheme_code = r.scheme_code AND r.period = '1Y'
        WHERE wf.watchlist_id = ?
        ORDER BY wf.added_at DESC
    ''', (watchlist_id,))
    
    funds = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(funds)

@app.route('/api/watchlists/<int:watchlist_id>/funds', methods=['POST'])
def add_to_watchlist(watchlist_id):
    data = request.json
    scheme_code = data.get('scheme_code')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            'INSERT INTO watchlist_funds (watchlist_id, scheme_code) VALUES (?, ?)',
            (watchlist_id, scheme_code)
        )
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    
    conn.close()
    return jsonify({'success': success})

@app.route('/api/watchlists/<int:watchlist_id>/funds/<scheme_code>', methods=['DELETE'])
def remove_from_watchlist(watchlist_id, scheme_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'DELETE FROM watchlist_funds WHERE watchlist_id = ? AND scheme_code = ?',
        (watchlist_id, scheme_code)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/compare', methods=['POST'])
def compare_funds():
    data = request.json
    scheme_codes = data.get('scheme_codes', [])
    
    if len(scheme_codes) < 2:
        return jsonify({'error': 'At least 2 funds required'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    results = []
    for code in scheme_codes:
        cursor.execute('SELECT * FROM schemes WHERE scheme_code = ?', (code,))
        scheme = cursor.fetchone()
        
        cursor.execute('''
            SELECT * FROM rankings WHERE scheme_code = ? AND period = '1Y'
        ''', (code,))
        ranking = cursor.fetchone()
        
        cursor.execute('''
            SELECT nav_date, nav FROM nav_history 
            WHERE scheme_code = ? ORDER BY nav_date DESC LIMIT 30
        ''', (code,))
        nav_data = [dict(row) for row in cursor.fetchall()]
        
        if scheme:
            results.append({
                'scheme': dict(scheme) if scheme else None,
                'ranking': dict(ranking) if ranking else None,
                'recent_nav': nav_data[0] if nav_data else None
            })
    
    conn.close()
    return jsonify(results)

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    limit = request.args.get('limit', 5)
    period = request.args.get('period', '1Y')
    category_type = request.args.get('type')
    
    if category_type:
        cursor.execute('''
            SELECT id, category_name FROM categories WHERE category_type = ?
        ''', (category_type,))
    else:
        cursor.execute('SELECT id, category_name FROM categories')
    
    categories = cursor.fetchall()
    
    results = []
    for cat in categories:
        cursor.execute('''
            SELECT r.scheme_code, s.scheme_name, s.fund_house,
                   r.rank, r.score, r.returns_1m, r.returns_3m, r.returns_6m, r.returns_1y,
                   r.volatility, r.sharpe_ratio
            FROM rankings r
            JOIN schemes s ON r.scheme_code = s.scheme_code
            JOIN fund_categories fc ON s.scheme_code = fc.scheme_code
            WHERE fc.category_id = ? AND r.period = ?
            ORDER BY r.rank ASC
            LIMIT ?
        ''', (cat['id'], period, limit))
        
        funds = [dict(row) for row in cursor.fetchall()]
        results.append({
            'category': cat['category_name'],
            'funds': funds
        })
    
    conn.close()
    return jsonify(results)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    init_db()
    app.run(debug=False, port=5001, use_reloader=False)
