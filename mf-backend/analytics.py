import sqlite3
import os
import math
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'data', 'mf_data.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def calculate_rolling_returns(nav_data, periods=None):
    if periods is None:
        periods = {
            '1M': 30, '3M': 90, '6M': 180,
            '1Y': 365, '2Y': 730, '3Y': 1095, '5Y': 1825
        }
    
    if len(nav_data) < 2:
        return {}
    
    returns = {}
    nav_data = sorted(nav_data, key=lambda x: x['nav_date'])
    
    for period_name, days in periods.items():
        if len(nav_data) > days:
            start_idx = len(nav_data) - days - 1
            if start_idx >= 0:
                start_nav = nav_data[start_idx]['nav']
                end_nav = nav_data[-1]['nav']
                
                if start_nav and end_nav and start_nav > 0:
                    absolute_return = ((end_nav - start_nav) / start_nav) * 100
                    
                    years = days / 365
                    annualized_return = ((end_nav / start_nav) ** (1/years) - 1) * 100 if years > 0 else 0
                    
                    returns[period_name] = {
                        'absolute': round(absolute_return, 2),
                        'annualized': round(annualized_return, 2)
                    }
    
    return returns

def calculate_volatility(nav_data):
    if len(nav_data) < 2:
        return None
    
    nav_data = sorted(nav_data, key=lambda x: x['nav_date'])
    returns = []
    
    for i in range(1, len(nav_data)):
        prev_nav = nav_data[i-1].get('nav')
        curr_nav = nav_data[i].get('nav')
        if prev_nav and curr_nav and prev_nav > 0 and curr_nav > 0:
            daily_return = (curr_nav - prev_nav) / prev_nav
            returns.append(daily_return)
    
    if not returns:
        return None
    
    mean_return = sum(returns) / len(returns)
    variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
    std_dev = math.sqrt(variance)
    
    annual_volatility = std_dev * math.sqrt(252) * 100
    
    return round(annual_volatility, 2)

def calculate_sharpe_ratio(nav_data, risk_free_rate=0.07):
    returns_list = []
    
    nav_data = sorted(nav_data, key=lambda x: x['nav_date'])
    
    for i in range(1, len(nav_data)):
        prev_nav = nav_data[i-1]['nav']
        curr_nav = nav_data[i]['nav']
        if prev_nav and curr_nav and prev_nav > 0:
            daily_return = (curr_nav - prev_nav) / prev_nav
            returns_list.append(daily_return)
    
    if not returns_list or len(returns_list) < 30:
        return None
    
    mean_return = sum(returns_list) / len(returns_list)
    variance = sum((r - mean_return) ** 2 for r in returns_list) / len(returns_list)
    std_dev = math.sqrt(variance)
    
    if std_dev == 0:
        return None
    
    annual_return = mean_return * 252
    annual_std = std_dev * math.sqrt(252)
    
    sharpe = (annual_return - risk_free_rate) / annual_std
    
    return round(sharpe, 2)

def calculate_max_drawdown(nav_data):
    if len(nav_data) < 2:
        return None
    
    nav_data = sorted(nav_data, key=lambda x: x['nav_date'])
    
    peak = nav_data[0]['nav']
    if not peak or peak <= 0:
        return None
    
    max_dd = 0
    
    for record in nav_data:
        if not record['nav'] or record['nav'] <= 0:
            continue
        if record['nav'] > peak:
            peak = record['nav']
        
        dd = (peak - record['nav']) / peak * 100
        if dd > max_dd:
            max_dd = dd
    
    return round(max_dd, 2)

def calculate_consistency(nav_data, period_days=365):
    if len(nav_data) < 30:
        return None
    
    nav_data = sorted(nav_data, key=lambda x: x['nav_date'])
    
    if len(nav_data) > period_days:
        nav_data = nav_data[-period_days:]
    
    positive_days = sum(
        1 for i in range(1, len(nav_data))
        if nav_data[i]['nav'] > nav_data[i-1]['nav']
    )
    
    consistency = (positive_days / (len(nav_data) - 1)) * 100 if len(nav_data) > 1 else 0
    
    return round(consistency, 2)

def get_analytics_for_fund(scheme_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT nav_date, nav FROM nav_history 
        WHERE scheme_code = ?
        ORDER BY nav_date DESC
        LIMIT 2000
    ''', (scheme_code,))
    
    nav_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    if not nav_data:
        return None
    
    returns = calculate_rolling_returns(nav_data)
    volatility = calculate_volatility(nav_data)
    sharpe = calculate_sharpe_ratio(nav_data)
    max_dd = calculate_max_drawdown(nav_data)
    consistency = calculate_consistency(nav_data)
    
    return {
        'scheme_code': scheme_code,
        'returns': returns,
        'volatility': volatility,
        'sharpe_ratio': sharpe,
        'max_drawdown': max_dd,
        'consistency': consistency
    }

def get_top_performers_by_category(category_name, period='1Y', limit=10):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT s.scheme_code, s.scheme_name, 
               r.returns_1m, r.returns_3m, r.returns_6m, 
               r.returns_1y, r.returns_2y, r.returns_3y,
               r.volatility, r.sharpe_ratio, r.score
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
    
    return results

if __name__ == '__main__':
    print("Testing analytics engine...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT scheme_code FROM schemes LIMIT 1')
    scheme = cursor.fetchone()
    conn.close()
    
    if scheme:
        analytics = get_analytics_for_fund(scheme[0])
        print(f"Analytics for {scheme[0]}:", analytics)
    else:
        print("No schemes found in database")
