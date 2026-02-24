import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'data', 'mf_data.db')

EQUITY_KEYWORDS = {
    'Large Cap': ['large cap', 'largecap', 'nifty 50', 'sensex', 'top 100', 'bluechip', 'blue chip', 'index'],
    'Mid Cap': ['mid cap', 'midcap', 'nifty midcap', 'mid 150'],
    'Small Cap': ['small cap', 'smallcap', 'nifty smallcap', 'small 100'],
    'Multi Cap': ['multi cap', 'multicap', 'multi-cap', 'diversified equity'],
    'Flexi Cap': ['flexi cap', 'flexicap', 'flexi-cap', 'dynamic', 'variable'],
    'ELSS': ['elss', 'tax saver', 'tax saver', 'equity linked savings', 'section 80c'],
    'Sectoral': ['sector', 'thematic', 'bank', 'it', 'technology', 'pharma', 'healthcare', 'fintech', 'psu', 'infrastructure', 'power', 'real estate']
}

DEBT_KEYWORDS = {
    'Liquid': ['liquid', 'overnight', 'money market'],
    'Ultra Short': ['ultra short', 'ultra-short', 'low duration', 'money market'],
    'Short Duration': ['short duration', 'short-term'],
    'Corporate Bond': ['corporate bond', 'corporate', 'cpse', 'psu bond'],
    'Gilt': ['gilt', 'gilts', 'government securities', 'govt securities', 'sovereign']
}

HYBRID_KEYWORDS = {
    'Aggressive Hybrid': ['aggressive hybrid', 'equity savings', 'balanced'],
    'Balanced Advantage': ['balanced advantage', 'balanced advantage', 'dynamic asset allocation', 'balanced']
}

CATEGORY_MAPPING = {
    'Income': ('DEBT', 'Short Duration'),
    'Growth': ('EQUITY', 'Large Cap'),
    'Dividend': ('EQUITY', 'Large Cap'),
    'Liquid': ('DEBT', 'Liquid'),
    'Money Market': ('DEBT', 'Liquid'),
    'Gilt': ('DEBT', 'Gilt'),
    'Corporate Bond': ('DEBT', 'Corporate Bond'),
    'Hybrid': ('HYBRID', 'Balanced Advantage'),
    'Aggressive Hybrid': ('HYBRID', 'Aggressive Hybrid'),
    'Balanced': ('HYBRID', 'Balanced Advantage'),
    'Equity': ('EQUITY', 'Large Cap'),
    'ELSS': ('EQUITY', 'ELSS'),
    'Tax Savings': ('EQUITY', 'ELSS'),
}

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def classify_fund(scheme_name, scheme_type=None, scheme_category=None):
    scheme_name_lower = scheme_name.lower() if scheme_name else ''
    
    if scheme_category:
        scheme_cat = scheme_category.strip()
        if scheme_cat in CATEGORY_MAPPING:
            cat_type, sub_cat = CATEGORY_MAPPING[scheme_cat]
            if sub_cat in ['Large Cap', 'Mid Cap', 'Small Cap', 'Multi Cap', 'Flexi Cap', 'ELSS', 'Sectoral']:
                return cat_type, classify_equity(scheme_name_lower)
            elif sub_cat in ['Liquid', 'Ultra Short', 'Short Duration', 'Corporate Bond', 'Gilt']:
                return cat_type, classify_debt(scheme_name_lower)
            return cat_type, sub_cat
    
    if scheme_type:
        scheme_type_lower = scheme_type.lower()
        
        if 'debt' in scheme_type_lower or 'liquid' in scheme_type_lower or 'bond' in scheme_type_lower or 'income' in scheme_type_lower:
            return 'DEBT', classify_debt(scheme_name_lower)
        elif 'hybrid' in scheme_type_lower or 'balanced' in scheme_type_lower:
            return 'HYBRID', classify_hybrid(scheme_name_lower)
        elif 'equity' in scheme_type_lower or 'elss' in scheme_type_lower:
            return 'EQUITY', classify_equity(scheme_name_lower)
    
    for category, keywords in HYBRID_KEYWORDS.items():
        for keyword in keywords:
            if keyword in scheme_name_lower:
                return 'HYBRID', category
    
    for category, keywords in DEBT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in scheme_name_lower:
                return 'DEBT', category
    
    for category, keywords in EQUITY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in scheme_name_lower:
                return 'EQUITY', category
    
    if 'equity' in scheme_name_lower:
        return 'EQUITY', 'Large Cap'
    
    if 'hybrid' in scheme_name_lower or 'balanced' in scheme_name_lower:
        return 'HYBRID', 'Balanced Advantage'
    
    return 'DEBT', 'Short Duration'

def classify_equity(scheme_name_lower):
    for category, keywords in EQUITY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in scheme_name_lower:
                return category
    return 'Large Cap'

def classify_debt(scheme_name_lower):
    for category, keywords in DEBT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in scheme_name_lower:
                return category
    return 'Short Duration'

def classify_hybrid(scheme_name_lower):
    for category, keywords in HYBRID_KEYWORDS.items():
        for keyword in keywords:
            if keyword in scheme_name_lower:
                return category
    return 'Balanced Advantage'

def classify_all_funds():
    print("Classifying all funds...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT scheme_code, scheme_name, scheme_type, scheme_category FROM schemes')
    schemes = cursor.fetchall()
    
    print(f"Classifying {len(schemes)} schemes...")
    
    for i, scheme in enumerate(schemes):
        scheme_code, scheme_name, scheme_type, scheme_category = scheme
        
        category_type, sub_category = classify_fund(scheme_name, scheme_type, scheme_category)
        
        cursor.execute(
            'SELECT id FROM categories WHERE category_name = ? AND category_type = ?',
            (sub_category, category_type)
        )
        category = cursor.fetchone()
        
        if category:
            cursor.execute('''
                INSERT OR REPLACE INTO fund_categories (scheme_code, category_id, sub_category)
                VALUES (?, ?, ?)
            ''', (scheme_code, category['id'], sub_category))
        
        if (i + 1) % 5000 == 0:
            conn.commit()
            print(f"Processed {i+1}/{len(schemes)}...")
    
    conn.commit()
    conn.close()
    print("Classification complete")

if __name__ == '__main__':
    classify_all_funds()
