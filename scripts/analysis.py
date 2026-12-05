import os
import pandas as pd
import numpy as np

pd.set_option('display.width', 200)
pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', '{:,.2f}'.format)

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(base, 'data', 'cleaned_data.csv')

if not os.path.exists(path):
    print('cleaned_data.csv not found. Run python scripts/clean.py first.')
    raise SystemExit

df = pd.read_csv(path, parse_dates=['Order_Date'])
df['Customer_Segment'] = df['Customer_Segment'].replace('Vip', 'VIP')
done = df[df['Order_Status'] == 'Completed'].copy()


def title(t):
    print()
    print('=' * 70)
    print(t)
    print('=' * 70)


title('1. EXECUTIVE TOPLINE KPIs (Completed orders)')
orders = len(done)
units = done['Quantity'].sum()
gross = done['Gross_Revenue'].sum()
net = done['Net_Revenue'].sum()
disc = gross - net
aov = net / orders
kpi = pd.DataFrame({
    'KPI': ['Total Completed Orders', 'Total Units Sold', 'Gross Revenue',
            'Total Discount Amount', 'Net Revenue', 'Average Order Value'],
    'Value': [orders, units, gross, disc, net, aov]
})
print(kpi.to_string(index=False))


title('2. CITY & ZONE REVENUE LEADERBOARD')
city = done.groupby(['Store_Zone', 'Store_City']).agg(
    Net_Revenue=('Net_Revenue', 'sum'),
    Orders=('Transaction_ID', 'count')
).reset_index()
city['AOV'] = city['Net_Revenue'] / city['Orders']
city['Revenue_Share_%'] = city['Net_Revenue'] / net * 100
city = city.sort_values('Net_Revenue', ascending=False).reset_index(drop=True)
city.index = city.index + 1
city.index.name = 'Rank'
print(city)
print()
zone = done.groupby('Store_Zone').agg(
    Net_Revenue=('Net_Revenue', 'sum'),
    Orders=('Transaction_ID', 'count')
)
zone['AOV'] = zone['Net_Revenue'] / zone['Orders']
zone['Revenue_Share_%'] = zone['Net_Revenue'] / net * 100
print(zone.sort_values('Net_Revenue', ascending=False))


title('3. CATEGORY & TOP SKU PERFORMANCE')
cat = done.groupby('Product_Category').agg(
    Net_Revenue=('Net_Revenue', 'sum'),
    Units_Sold=('Quantity', 'sum'),
    Avg_Discount=('Discount_Pct', 'mean')
)
cat['Avg_Discount_%'] = cat['Avg_Discount'] * 100
cat = cat.drop(columns='Avg_Discount').sort_values('Net_Revenue', ascending=False)
print(cat)
print()
print('Top 5 SKUs by Net Revenue')
sku = done.groupby('Product_SKU').agg(
    Product_Category=('Product_Category', 'first'),
    Net_Revenue=('Net_Revenue', 'sum'),
    Units_Sold=('Quantity', 'sum')
).sort_values('Net_Revenue', ascending=False).head(5)
print(sku)


title('4. MONTHLY REVENUE TREND & MoM GROWTH')
month = done.groupby('Order_Month').agg(
    Net_Revenue=('Net_Revenue', 'sum'),
    Orders=('Transaction_ID', 'count')
)
month['MoM_Growth_%'] = month['Net_Revenue'].pct_change() * 100
print(month)
best = month['Net_Revenue'].idxmax()
worst = month['Net_Revenue'].idxmin()
print()
print('Best month :', best, '->', round(month.loc[best, 'Net_Revenue'], 2))
print('Worst month:', worst, '->', round(month.loc[worst, 'Net_Revenue'], 2))


title('5. DAY-OF-WEEK SHOPPING BEHAVIOR')
days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
dow = done.groupby('Order_DayOfWeek').agg(
    Orders=('Transaction_ID', 'count'),
    Net_Revenue=('Net_Revenue', 'sum')
).reindex(days)
dow['AOV'] = dow['Net_Revenue'] / dow['Orders']
print(dow)
print()
print('Peak traffic day:', dow['Orders'].idxmax(), '(', dow['Orders'].max(), 'orders )')
print('Peak revenue day:', dow['Net_Revenue'].idxmax())
print()
done['Day_Type'] = np.where(done['Order_DayOfWeek'].isin(['Saturday', 'Sunday']), 'Weekend', 'Weekday')
wk = done.groupby('Day_Type').agg(
    Orders=('Transaction_ID', 'count'),
    Net_Revenue=('Net_Revenue', 'sum'),
    Days=('Order_Date', 'nunique')
)
wk['AOV'] = wk['Net_Revenue'] / wk['Orders']
wk['Orders_Per_Day'] = wk['Orders'] / wk['Days']
wk['Revenue_Per_Day'] = wk['Net_Revenue'] / wk['Days']
print(wk)


title('6. CUSTOMER SEGMENT VALUE & REPEAT RATE')
seg = done.groupby('Customer_Segment').agg(
    Net_Revenue=('Net_Revenue', 'sum'),
    Orders=('Transaction_ID', 'count'),
    Avg_Discount=('Discount_Pct', 'mean')
)
seg['AOV'] = seg['Net_Revenue'] / seg['Orders']
seg['Avg_Discount_%'] = seg['Avg_Discount'] * 100
known = done[done['Customer_ID'] != 'GUEST']
cnt = known.groupby(['Customer_Segment', 'Customer_ID']).size().reset_index(name='n')
cnt['repeat'] = cnt['n'] > 1
rep = cnt.groupby('Customer_Segment')['repeat'].mean() * 100
seg['Repeat_Rate_%'] = rep
seg = seg.drop(columns='Avg_Discount').reindex(['VIP', 'Loyalty', 'Regular', 'New'])
print(seg)


title('7. FULFILLMENT & RETURN / CANCELLATION AUDIT')
order_st = ['Completed', 'Returned', 'Cancelled', 'Pending']
overall = df['Order_Status'].value_counts(normalize=True).reindex(order_st) * 100
print('Overall status distribution (%)')
print(overall.to_frame('Share_%'))
print()
print('Status distribution by Product_Category (% of category orders)')
bycat = pd.crosstab(df['Product_Category'], df['Order_Status'], normalize='index') * 100
print(bycat.reindex(columns=order_st))
print()
lost = df[df['Order_Status'].isin(['Returned', 'Cancelled'])]
loss = lost.groupby('Order_Status')['Gross_Revenue'].sum()
print('Gross Revenue lost')
print(loss.to_frame('Gross_Revenue_Lost'))
print('Total lost:', round(loss.sum(), 2))
print('As % of all gross revenue:', round(loss.sum() / df['Gross_Revenue'].sum() * 100, 2), '%')


title('8. DELIVERY SPEED vs CUSTOMER SATISFACTION')
r = df['Delivery_Days'].corr(df['Customer_Rating'])
print('Pearson correlation (Delivery_Days vs Customer_Rating):', round(r, 4))
dd = df[(df['Delivery_Days'] >= 0) & (df['Delivery_Days'] <= 7)]
dtab = dd.groupby('Delivery_Days').agg(
    Mean_Rating=('Customer_Rating', 'mean'),
    Orders=('Transaction_ID', 'count')
)
dtab = dtab.reindex(range(0, 8))
print(dtab)


title('9. DISCOUNT TIER ELASTICITY (Completed orders)')
bins = [-1, 0, 0.10, 0.20, 1.0]
labels = ['0% (Full Price)', '1%-10% (Low)', '11%-20% (Medium)', '>20% (Deep)']
done['Tier'] = pd.cut(done['Discount_Pct'], bins=bins, labels=labels)
tier = done.groupby('Tier', observed=False).agg(
    Orders=('Transaction_ID', 'count'),
    Avg_Units_Per_Order=('Quantity', 'mean'),
    Avg_Net_Rev_Per_Order=('Net_Revenue', 'mean')
)
print(tier)


title('10. PAYMENT METHOD ADOPTION & CITY CROSS-TAB (Completed orders)')
pay = done.groupby('Payment_Method').agg(
    Transactions=('Transaction_ID', 'count'),
    Net_Revenue=('Net_Revenue', 'sum')
)
pay['Revenue_Share_%'] = pay['Net_Revenue'] / net * 100
pay['AOV'] = pay['Net_Revenue'] / pay['Transactions']
print(pay.sort_values('Net_Revenue', ascending=False))
print()
print('Payment method share (%) within each city')
ct = pd.crosstab(done['Payment_Method'], done['Store_City'], normalize='columns') * 100
print(ct)

