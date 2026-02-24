import sqlite3
import os
import math
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'data', 'mf_data.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def xirr(cash_flows: List[Tuple[datetime, float]]) -> float:
    """
    Calculate XIRR (Extended Internal Rate of Return) for irregular cash flows.
    cash_flows: List of (date, amount) tuples. Negative for investments, positive for redemptions.
    """
    if not cash_flows or len(cash_flows) < 2:
        return 0.0
    
    def xnpv(rate, cash_flows):
        return sum(cf[1] / (1 + rate) ** ((cf[0] - cash_flows[0][0]).days / 365) for cf in cash_flows)
    
    rate = 0.1
    max_iterations = 100
    tolerance = 1e-6
    
    for _ in range(max_iterations):
        npv = xnpv(rate, cash_flows)
        
        if abs(npv) < tolerance:
            return rate * 100
        
        derivative = sum(
            -cf[1] * ((cf[0] - cash_flows[0][0]).days / 365) / (1 + rate) ** (((cf[0] - cash_flows[0][0]).days / 365) + 1)
            for cf in cash_flows
        )
        
        if abs(derivative) < tolerance:
            break
        
        rate = rate - npv / derivative
    
    return rate * 100

def calculate_sip_returns(scheme_code: str, monthly_investment: float, start_date: str = None, end_date: str = None) -> Dict:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = 'SELECT nav_date, nav FROM nav_history WHERE scheme_code = ?'
    params = [scheme_code]
    
    if start_date:
        query += ' AND nav_date >= ?'
        params.append(start_date)
    
    if end_date:
        query += ' AND nav_date <= ?'
        params.append(end_date)
    
    query += ' ORDER BY nav_date ASC'
    
    cursor.execute(query, params)
    nav_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    if len(nav_data) < 2:
        return {'error': 'Insufficient data'}
    
    total_invested = 0
    total_units = 0
    investment_dates = []
    cash_flows = []
    
    nav_by_date = {record['nav_date']: record['nav'] for record in nav_data}
    sorted_dates = sorted(nav_by_date.keys())
    
    for i, date in enumerate(sorted_dates):
        nav = nav_by_date[date]
        
        if nav > 0:
            total_invested += monthly_investment
            units = monthly_investment / nav
            total_units += units
            
            investment_dates.append(date)
            cash_flows.append((datetime.strptime(date, '%Y-%m-%d'), -monthly_investment))
    
    if total_units > 0 and sorted_dates:
        final_nav = nav_by_date[sorted_dates[-1]]
        current_value = total_units * final_nav
        cash_flows.append((datetime.strptime(sorted_dates[-1], '%Y-%m-%d'), current_value))
        
        xirr_value = xirr(cash_flows)
        
        absolute_return = current_value - total_invested
        percent_return = (absolute_return / total_invested) * 100 if total_invested > 0 else 0
        
        if len(sorted_dates) > 1:
            first_date = datetime.strptime(sorted_dates[0], '%Y-%m-%d')
            last_date = datetime.strptime(sorted_dates[-1], '%Y-%m-%d')
            years = (last_date - first_date).days / 365
            cagr = ((current_value / total_invested) ** (1/years) - 1) * 100 if years > 0 and total_invested > 0 else 0
        else:
            cagr = 0
        
        return {
            'scheme_code': scheme_code,
            'total_invested': round(total_invested, 2),
            'current_value': round(current_value, 2),
            'total_units': round(total_units, 4),
            'absolute_return': round(absolute_return, 2),
            'percent_return': round(percent_return, 2),
            'xirr': round(xirr_value, 2),
            'cagr': round(cagr, 2),
            'start_date': sorted_dates[0],
            'end_date': sorted_dates[-1],
            'investment_period_years': round((last_date - first_date).days / 365, 2)
        }
    
    return {'error': 'Could not calculate returns'}

def calculate_sip_milestones(scheme_code: str, monthly_investment: float, target_years: List[int] = None) -> Dict:
    if target_years is None:
        target_years = [1, 2, 3, 5, 7, 10]
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT nav_date, nav FROM nav_history WHERE scheme_code = ? ORDER BY nav_date ASC', (scheme_code,))
    nav_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    if len(nav_data) < 30:
        return {'error': 'Insufficient data'}
    
    nav_by_date = {record['nav_date']: record['nav'] for record in nav_data}
    sorted_dates = sorted(nav_by_date.keys())
    
    first_date = datetime.strptime(sorted_dates[0], '%Y-%m-%d')
    milestones = []
    
    for years in target_years:
        target_date = first_date + timedelta(days=years * 365)
        target_date_str = target_date.strftime('%Y-%m-%d')
        
        relevant_dates = [d for d in sorted_dates if d <= target_date_str]
        
        if not relevant_dates:
            continue
        
        total_invested = monthly_investment * len(relevant_dates)
        total_units = sum(monthly_investment / nav_by_date[d] for d in relevant_dates)
        
        final_nav = nav_by_date[relevant_dates[-1]]
        current_value = total_units * final_nav
        
        absolute_return = current_value - total_invested
        percent_return = (absolute_return / total_invested) * 100 if total_invested > 0 else 0
        
        milestones.append({
            'years': years,
            'target_date': target_date_str,
            'total_invested': round(total_invested, 2),
            'current_value': round(current_value, 2),
            'absolute_return': round(absolute_return, 2),
            'percent_return': round(percent_return, 2)
        })
    
    return {
        'scheme_code': scheme_code,
        'monthly_investment': monthly_investment,
        'milestones': milestones
    }

def compare_sip_funds(scheme_codes: List[str], monthly_investment: float, years: int = 1) -> List[Dict]:
    results = []
    
    for scheme_code in scheme_codes:
        result = calculate_sip_returns(scheme_code, monthly_investment)
        
        if 'error' not in result:
            results.append(result)
    
    results.sort(key=lambda x: x.get('percent_return', 0), reverse=True)
    
    for i, result in enumerate(results):
        result['rank'] = i + 1
    
    return results

if __name__ == '__main__':
    print("Testing SIP engine...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT scheme_code FROM schemes LIMIT 1')
    scheme = cursor.fetchone()
    conn.close()
    
    if scheme:
        result = calculate_sip_returns(scheme[0], 1000)
        print(f"SIP result for {scheme[0]}:", result)
    else:
        print("No schemes found")
