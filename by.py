import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

# ==========================================
# CONFIGURATION
# ==========================================
# We must use headers, otherwise Banggood will block the request immediately.
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Referer": "https://www.google.com/",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1"
}

categories = {
    "Electronics": "https://www.banggood.com/Wholesale-Electronics-ca-2001.html",
    "Smartphones": "https://www.banggood.com/Wholesale-Phones-and-Accessories-ca-1001.html",
    "Home & Garden": "https://www.banggood.com/Wholesale-Home,Garden-and-Furniture-ca-12001.html"
}

all_products = []

# ==========================================
# SCRAPING LOOP (No Browser Required)
# ==========================================
print("Starting lightweight scrape (Requests + BeautifulSoup)...")

for cat_name, cat_url in categories.items():
    print(f"\n--- Scraping Category: {cat_name} ---")

    for page in range(1, 3):
        # Construct URL (Banggood typically uses ?page=X)
        url = f"{cat_url}?page={page}"
        print(f"Requesting: {url}")

        try:
            # 1. Send HTTP Request
            response = requests.get(url, headers=HEADERS, timeout=10)
            
            # Check if we got blocked
            if response.status_code != 200:
                print(f"❌ Failed to retrieve page {page}. Status: {response.status_code}")
                continue

            # 2. Parse HTML
            soup = BeautifulSoup(response.text, "html.parser")

            # 3. Extract Products
            # Attempt to find the main product container
            # Note: Selectors might vary as we are not executing JS
            products = soup.select('.p-wrap') 
            if not products:
                products = soup.select('li.product-item')
            
            print(f"Found {len(products)} items on page {page}")

            if len(products) == 0:
                print("⚠ No products found. The site might require JavaScript (Selenium).")
            
            for p in products:
                try:
                    # Extract Name
                    name_tag = p.select_one('.title') or p.select_one('a.title')
                    name = name_tag.get_text(strip=True) if name_tag else "N/A"

                    # Extract Price
                    price_tag = p.select_one('.price') or p.select_one('.price-box')
                    price = price_tag.get_text(strip=True) if price_tag else "N/A"

                    # Extract URL
                    link_tag = p.select_one('a')
                    link = link_tag['href'] if link_tag else "N/A"
                    if link != "N/A" and not link.startswith('http'):
                        link = "https:" + link if link.startswith('//') else "https://www.banggood.com" + link

                    # Extract Review Count (Often missing in static HTML)
                    review_tag = p.select_one('.review-text') or p.select_one('.review-num')
                    reviews = review_tag.get_text(strip=True) if review_tag else "0"

                    all_products.append({
                        "Category": cat_name,
                        "Name": name,
                        "Price": price,
                        "Reviews": reviews,
                        "URL": link
                    })

                except AttributeError:
                    continue

        except Exception as e:
            print(f"Error fetching page: {e}")

        # Be polite to the server
        time.sleep(random.uniform(1, 3))

# ==========================================
# SAVE DATA
# ==========================================
if all_products:
    df = pd.DataFrame(all_products)
    df.to_csv("banggood_scraped_data.csv", index=False, encoding='utf-8-sig')
    print(f"\n✅ Success! Scraped {len(all_products)} items.")
    print(df.head())
else:
    print("\n❌ No data collected. If this fails, you MUST use the Selenium version.")