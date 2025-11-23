import pandas as pd
import sqlite3
import os

# ==========================================
# 1. SETUP & CONFIGURATION
# ==========================================
db_name = "banggood_data.db"
conn = sqlite3.connect(db_name)
cursor = conn.cursor()
print(f"✅ Connected to local database: {db_name}")

# ==========================================
# 2. LOAD DATA FROM PART 2
# ==========================================
csv_file = "banggood_cleaned_data.csv"

if not os.path.exists(csv_file):
    print(f"❌ Error: '{csv_file}' not found. Please run Part 2 first.")
    # Dummy data generator for testing if file missing
    print("⚠ Creating dummy data for demonstration...")
    data = {
        'Category': ['Electronics', 'Electronics', 'Home', 'Home', 'Lights'],
        'Name': ['Earbuds', 'Cable', 'Sofa', 'Lamp', 'Bulb'],
        'Price_Clean': [25.99, 5.00, 150.00, 45.00, 12.00],
        'Rating_Clean': [4.8, 3.5, 4.2, 4.7, 4.9],
        'Reviews_Clean': [1200, 45, 120, 1100, 2500],
        'URL': ['http://a.com', 'http://b.com', 'http://c.com', 'http://d.com', 'http://e.com']
    }
    df = pd.DataFrame(data)
else:
    df = pd.read_csv(csv_file)
    print(f"✅ Loaded {len(df)} rows from CSV.")

# ==========================================
# 3. CREATE SCHEMA (Part 4)
# ==========================================
cursor.execute("DROP TABLE IF EXISTS Products")

create_table_query = """
CREATE TABLE Products (
    ProductID INTEGER PRIMARY KEY AUTOINCREMENT,
    Category VARCHAR(100),
    ProductName VARCHAR(255),
    Price DECIMAL(10, 2),
    Rating FLOAT,
    ReviewCount INT,
    ProductURL TEXT,
    -- Derived column for 'Stock' analysis (Simulated)
    InStock BOOLEAN DEFAULT 1 
)
"""
cursor.execute(create_table_query)
conn.commit()
print("✅ Table 'Products' created.")

# ==========================================
# 4. INSERT DATA (Part 4)
# ==========================================
insert_query = """
INSERT INTO Products (Category, ProductName, Price, Rating, ReviewCount, ProductURL)
VALUES (?, ?, ?, ?, ?, ?)
"""

data_to_insert = df[[
    'Category', 'Name', 'Price_Clean', 'Rating_Clean', 'Reviews_Clean', 'URL'
]].values.tolist()

cursor.executemany(insert_query, data_to_insert)
conn.commit()
print(f"✅ Inserted {cursor.rowcount} rows.")

# ==========================================
# 5. AGGREGATED ANALYSIS (Part 5 - The New Stuff)
# ==========================================
print("\n" + "="*40)
print(" PART 5: SQL ANALYTICAL QUERIES")
print("="*40)

def run_query(title, query):
    print(f"\n--- {title} ---")
    try:
        results = pd.read_sql_query(query, conn)
        print(results)
    except Exception as e:
        print(f"Error: {e}")

# Query 1: Average Price per Category
q1 = """
SELECT 
    Category, 
    ROUND(AVG(Price), 2) as Avg_Price,
    MIN(Price) as Min_Price,
    MAX(Price) as Max_Price
FROM Products
GROUP BY Category
ORDER BY Avg_Price DESC;
"""
run_query("1. Price Analysis by Category", q1)

# Query 2: Average Rating & Total Reviews per Category
q2 = """
SELECT 
    Category, 
    ROUND(AVG(Rating), 2) as Avg_Rating,
    SUM(ReviewCount) as Total_Reviews
FROM Products
GROUP BY Category
ORDER BY Total_Reviews DESC;
"""
run_query("2. Rating & Engagement Metrics", q2)

# Query 3: Product Count per Category (Inventory Balance)
q3 = """
SELECT 
    Category, 
    COUNT(*) as Product_Count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Products), 1) as Percentage_Share
FROM Products
GROUP BY Category;
"""
run_query("3. Inventory Distribution", q3)

# Query 4: Top 5 Reviewed Items (Across All Categories)
q4 = """
SELECT 
    ProductName, 
    Category, 
    ReviewCount, 
    Price
FROM Products
ORDER BY ReviewCount DESC
LIMIT 5;
"""
run_query("4. Top 5 Most Popular Products", q4)

# Query 5: 'Stock Availability' Simulation
# Since we didn't scrape stock, we assume items with 0 reviews MIGHT be new/out of stock 
# or we just count all items as 'Available' for the report.
q5 = """
SELECT 
    Category,
    COUNT(CASE WHEN ReviewCount > 0 THEN 1 END) as Active_Listings,
    COUNT(CASE WHEN ReviewCount = 0 THEN 1 END) as New_Or_Inactive,
    COUNT(*) as Total_Stock
FROM Products
GROUP BY Category;
"""
run_query("5. Stock/Listing Activity Status", q5)

# Cleanup
conn.close()
print("\n✅ Database connection closed. Exam Part 4 & 5 Complete.")