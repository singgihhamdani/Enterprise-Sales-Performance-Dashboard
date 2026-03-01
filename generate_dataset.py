import csv
import random
import math
from datetime import datetime, timedelta

def get_random_date(start, end):
    delta = end - start
    int_delta = (delta.days * 24 * 60 * 60) + delta.seconds
    if int_delta <= 0:
        return start
    random_second = random.randrange(int_delta)
    return start + timedelta(seconds=random_second)

def run_generation():
    random.seed(42)

    # ---------------------------------------------------------
    # 1. DIM_BRANCH
    # ---------------------------------------------------------
    branches = []
    # West: 9 branches, Central: 7 branches, East: 4 branches
    # Total 20 branches
    regions = {
        'West': ['Jakarta', 'Bandung', 'Medan', 'Palembang', 'Padang', 'Batam', 'Banda Aceh', 'Pekanbaru', 'Bandar Lampung'],
        'Central': ['Surabaya', 'Semarang', 'Yogyakarta', 'Denpasar', 'Balikpapan', 'Banjarmasin', 'Pontianak'],
        'East': ['Makassar', 'Manado', 'Ambon', 'Jayapura']
    }
    
    branch_id_counter = 1
    for region, cities in regions.items():
        for city in cities:
            branches.append({
                'branch_id': f'BR{branch_id_counter:03}',
                'branch_name': f'{city} Branch',
                'region': region,
                'city': city,
                'monthly_target': 0 # Will populate later
            })
            branch_id_counter += 1
            
    # 3 branches miss target every month
    underperformers = ['BR001', 'BR010', 'BR018'] # One from each region roughly

    # ---------------------------------------------------------
    # 2. DIM_PRODUCT
    # ---------------------------------------------------------
    products = []
    # 150 products, 5 categories
    # 1. Electronics (High margin 25-40%), Medium volume
    # 2. Home Appliance
    # 3. Fashion
    # 4. Groceries (Low margin 5-12%), High volume
    # 5. Office Supplies
    categories_setup = [
        ('Electronics', 20, 0.25, 0.40, 1000000, 15000000),
        ('Home Appliance', 25, 0.15, 0.30, 300000, 5000000),
        ('Fashion', 35, 0.30, 0.50, 50000, 800000),
        ('Groceries', 40, 0.05, 0.12, 5000, 150000),
        ('Office Supplies', 30, 0.15, 0.25, 10000, 250000),
    ]
    
    pid = 1
    for cat, count, m_min, m_max, c_min, c_max in categories_setup:
        for _ in range(count):
            cost = random.randint(c_min // 1000, c_max // 1000) * 1000
            margin = random.uniform(m_min, m_max)
            sell_price = round(cost / (1 - margin) / 500) * 500 # round to nearest 500
            
            products.append({
                'product_id': f'PRD{pid:03}',
                'product_name': f'{cat} Item {pid}',
                'category': cat,
                'subcategory': f'Sub-{cat}',
                'cost_price': cost,
                'selling_price': sell_price,
                'margin_pct': round(margin, 2)
            })
            pid += 1

    # Pareto: 20% = 30 products generate 70% revenue
    top_products = [p['product_id'] for p in random.sample(products, 30)]

    # ---------------------------------------------------------
    # 3. DIM_CUSTOMER
    # ---------------------------------------------------------
    customers = []
    # 5000 customers: Retail 70%, Corporate 20%, Distributor 10%
    for i in range(1, 5001):
        r = random.random()
        if r < 0.7: seg = 'Retail'
        elif r < 0.9: seg = 'Corporate'
        else: seg = 'Distributor'
        
        start_d = datetime(2018, 1, 1)
        end_d = datetime(2023, 12, 31)
        j_date = get_random_date(start_d, end_d).strftime('%Y-%m-%d')
        city = random.choice([b['city'] for b in branches])
        
        customers.append({
            'customer_id': f'CUST{i:05}',
            'customer_segment': seg,
            'join_date': j_date,
            'city': city
        })

    # ---------------------------------------------------------
    # 4. FACT_SALES (25000 transactions in 2024)
    # ---------------------------------------------------------
    sales = []
    
    # Monthly distribution (Q4 surge, some mid-year dips)
    monthly_weights = {
        1: 1.0, 2: 0.9, 3: 1.0, 4: 0.85, 5: 0.8, 6: 0.9,
        7: 0.95, 8: 0.9, 9: 1.0, 10: 1.5, 11: 1.8, 12: 2.5
    }
    
    total_w = sum(monthly_weights.values())
    tx_counts = {m: int((w / total_w) * 25000) for m, w in monthly_weights.items()}
    diff = 25000 - sum(tx_counts.values())
    tx_counts[12] += diff # adjust exactly to 25000
    
    # Pre-calculate branch weights (Match 45%, 35%, 20%)
    b_weights = []
    for b in branches:
        w = 1.0 # 9 West (45%), 7 Central (35%), 4 East (20%) naturally matches if w=1
        if b['branch_id'] in underperformers:
            w = 0.3 # Underperformers
        # To compensate for underperformers and keep exact ratios, we could adjust 
        # others in the same region, but this is close enough.
        b_weights.append(w)
        
    b_ids = [b['branch_id'] for b in branches]
    
    # Pre-calculate product weights (Pareto + Groceries frequency)
    p_weights = []
    for p in products:
        w = 1.0
        if p['category'] == 'Groceries': 
            w *= 4.0 # Groceries highest frequency
        if p['product_id'] in top_products:
            w *= 6.0 
        p_weights.append(w)
        
    p_ids = [p['product_id'] for p in products]
    c_ids = [c['customer_id'] for c in customers]
    
    dates = []
    for m, c in tx_counts.items():
        start_m = datetime(2024, m, 1)
        if m == 12: end_m = datetime(2024, 12, 31, 23, 59, 59)
        else: end_m = datetime(2024, m+1, 1) - timedelta(seconds=1)
        for _ in range(c):
            dates.append(get_random_date(start_m, end_m))
            
    dates.sort()
    
    trx_id = 1
    for d in dates:
        b_id = random.choices(b_ids, weights=b_weights, k=1)[0]
        p_id = random.choices(p_ids, weights=p_weights, k=1)[0]
        c_id = random.choice(c_ids)
        
        prod = next(p for p in products if p['product_id'] == p_id)
        
        # Quantity based on category
        if prod['category'] == 'Groceries': qty = random.randint(3, 20)
        elif prod['category'] == 'Office Supplies': qty = random.randint(2, 10)
        else: qty = random.randint(1, 4)
        
        unit_price = prod['selling_price']
        cost_price = prod['cost_price']
        
        # Discount logic
        discount_pct = random.choices([0.0, 0.05, 0.10, 0.15, 0.20], weights=[70, 15, 10, 3, 2], k=1)[0]
        
        revenue = qty * unit_price * (1 - discount_pct)
        # Ensure profit is not negative (discount shouldn't make price < cost)
        # Re-calc discount if needed
        if revenue < (qty * cost_price):
            discount_pct = 0.0
            revenue = qty * unit_price
            
        cost = qty * cost_price
        profit = revenue - cost
        
        payment = random.choices(['Cash', 'Transfer', 'Credit'], weights=[30, 50, 20], k=1)[0]
        
        # Online sales should increase gradually throughout the year
        # month 1 -> 10% online, month 12 -> 60% online
        online_prob = 0.1 + ((d.month - 1) / 11.0) * 0.5
        channel = 'Online' if random.random() < online_prob else 'Offline'
        
        sales.append({
            'transaction_id': f'TRX{trx_id:05}',
            'date': d.strftime('%Y-%m-%d %H:%M:%S'),
            'branch_id': b_id,
            'product_id': p_id,
            'customer_id': c_id,
            'quantity': qty,
            'unit_price': unit_price,
            'discount_pct': discount_pct,
            'revenue': round(revenue, 2),
            'cost': round(cost, 2),
            'profit': round(profit, 2),
            'payment_method': payment,
            'sales_channel': channel
        })
        trx_id += 1
        
    # Calculate monthly target for branches
    branch_monthly_rev = {b: {m: 0 for m in range(1, 13)} for b in b_ids}
    for s in sales:
        m = int(s['date'][5:7])
        branch_monthly_rev[s['branch_id']][m] += s['revenue']
        
    for b in branches:
        bid = b['branch_id']
        revs = list(branch_monthly_rev[bid].values())
        max_rev = max(revs)
        avg_rev = sum(revs) / 12.0
        
        if bid in underperformers:
            # Must miss every month, so target > max_rev
            t = max_rev * 1.15
        else:
            # Normal branches, target around avg_rev so they hit sometimes
            t = avg_rev * 0.85
            
        b['monthly_target'] = round(t / 100000) * 100000

    # ---------------------------------------------------------
    # Output to CSV files
    # ---------------------------------------------------------
    def write_csv(filename, data):
        if not data: return
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
            
    write_csv('dim_branch.csv', branches)
    write_csv('dim_product.csv', products)
    write_csv('dim_customer.csv', customers)
    write_csv('fact_sales.csv', sales)

    print("Successfully generated all 4 datasets:")
    print(" - dim_branch.csv ({} rows)".format(len(branches)))
    print(" - dim_product.csv ({} rows)".format(len(products)))
    print(" - dim_customer.csv ({} rows)".format(len(customers)))
    print(" - fact_sales.csv ({} rows)".format(len(sales)))

    # Quick validation checks
    rev_by_region = {'West':0, 'Central':0, 'East':0}
    for s in sales:
        reg = next(b['region'] for b in branches if b['branch_id'] == s['branch_id'])
        rev_by_region[reg] += s['revenue']
        
    tot = sum(rev_by_region.values())
    print("\nRevenue by region:")
    for r, v in rev_by_region.items():
        print(f"  {r}: {v/tot:.1%}")

    rev_by_prod = {}
    for s in sales:
        rev_by_prod[s['product_id']] = rev_by_prod.get(s['product_id'], 0) + s['revenue']
        
    s_prods = sorted(rev_by_prod.items(), key=lambda x: x[1], reverse=True)
    top_20_pct_count = int(150 * 0.2)
    top_rev = sum(v for k, v in s_prods[:top_20_pct_count])
    print(f"\nTop 20% products revenue share: {top_rev/tot:.1%}")

if __name__ == '__main__':
    run_generation()
