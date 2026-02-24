import sqlite3
import os
from analytics import get_analytics_for_fund

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'data', 'mf_data.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def calculate_composite_score(analytics):
    if not analytics or not analytics.get('returns'):
        return 0
    
    returns = analytics.get('returns', {})
    volatility = analytics.get('volatility')
    sharpe = analytics.get('sharpe_ratio')
    consistency = analytics.get('consistency')
    
    score = 0
    
    if returns.get('1Y', {}).get('annualized'):
        returns_score = min(returns['1Y']['annualized'] / 20 * 100, 100)
        score += returns_score * 0.4
    
    if returns.get('3Y', {}).get('annualized'):
        returns_3y_score = min(returns['3Y']['annualized'] / 15 * 100, 100)
        score += returns_3y_score * 0.2
    
    if sharpe is not None:
        sharpe_score = min(max(sharpe * 20, 0), 100)
        score += sharpe_score * 0.25
    
    if consistency is not None:
        score += consistency * 0.15
    
    return round(score, 2)

def update_rankings(period='1Y'):
    print(f"Calculating rankings for period: {period}...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT scheme_code FROM schemes')
    schemes = [row[0] for row in cursor.fetchall()]
    
    print(f"Ranking {len(schemes)} schemes...")
    
    for i, scheme_code in enumerate(schemes):
        if i % 1000 == 0:
            print(f"Processed {i}/{len(schemes)}...")
        
        try:
            analytics = get_analytics_for_fund(scheme_code)
        except Exception as e:
            continue
        
        if not analytics or not analytics.get('returns'):
            continue
        
        returns = analytics.get('returns', {})
        
        cursor.execute('''
            INSERT OR REPLACE INTO rankings
            (scheme_code, period, rank, score,
             returns_1m, returns_3m, returns_6m,
             returns_1y, returns_2y, returns_3y, returns_5y,
             volatility, sharpe_ratio)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            scheme_code,
            period,
            0,
            calculate_composite_score(analytics),
            returns.get('1M', {}).get('absolute'),
            returns.get('3M', {}).get('absolute'),
            returns.get('6M', {}).get('absolute'),
            returns.get('1Y', {}).get('absolute'),
            returns.get('2Y', {}).get('absolute'),
            returns.get('3Y', {}).get('absolute'),
            returns.get('5Y', {}).get('absolute'),
            analytics.get('volatility'),
            analytics.get('sharpe_ratio')
        ))
    
    cursor.execute('''
        UPDATE rankings
        SET rank = (
            SELECT ROW_NUMBER() OVER (ORDER BY score DESC)
            FROM rankings r2
            WHERE r2.scheme_code = rankings.scheme_code AND r2.period = rankings.period
        )
        WHERE period = ?
    ''', (period,))
    
    conn.commit()
    conn.close()
    
    print(f"Rankings updated for period: {period}")

def get_rankings_by_category(category_name, period='1Y', limit=20):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT r.*, s.scheme_name, c.category_name
        FROM rankings r
        JOIN schemes s ON r.scheme_code = s.scheme_code
        JOIN fund_categories fc ON s.scheme_code = fc.scheme_code
        JOIN categories c ON fc.category_id = c.id
        WHERE c.category_name = ? AND r.period = ?
        ORDER BY r.rank ASC
        LIMIT ?
    ''', (category_name, period, limit))
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return results

def get_fund_rank(scheme_code, period='1Y'):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT rank, score, returns_1y, volatility, sharpe_ratio
        FROM rankings
        WHERE scheme_code = ? AND period = ?
    ''', (scheme_code, period))
    
    result = cursor.fetchone()
    conn.close()
    
    return dict(result) if result else None

def get_all_rankings(period='1Y', limit=100):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT r.*, s.scheme_name, c.category_name
        FROM rankings r
        JOIN schemes s ON r.scheme_code = s.scheme_code
        LEFT JOIN fund_categories fc ON s.scheme_code = fc.scheme_code
        LEFT JOIN categories c ON fc.category_id = c.id
        WHERE r.period = ?
        ORDER BY r.rank ASC
        LIMIT ?
    ''', (period, limit))
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return results

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        period = sys.argv[1]
    else:
        period = '1Y'
    
    update_rankings(period)
