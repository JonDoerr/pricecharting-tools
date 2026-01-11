import re
import statistics
import math
import matplotlib.pyplot as plt

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time

# --- Setup ---
options = Options()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)

url = "https://www.pricecharting.com/wishlist?user=escgznkjr743gktty2hldjqtpi"  # <-- Replace with your URL
driver.get(url)

# --- Scroll to bottom until no more content ---
scroll_pause = 1.0
last_height = driver.execute_script("return document.body.scrollHeight")

while True:
    # Scroll down
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(scroll_pause)

    # Check if height changed
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        break
    last_height = new_height

# --- Grab all <tr> elements with data-product attribute ---
trs = driver.find_elements(By.CSS_SELECTOR, "tr[data-product]")

print(f"Found {len(trs)} rows with data-product attribute.")

# Extract JUST the attribute values
product_values = [tr.get_attribute("data-product") for tr in trs]

print("Collected data-product values:")
print(product_values)

# PT 2
cartridge = ["GameBoy Advance", "Nintendo 64", "NES", "Super Nintendo", "GameBoy", "GameBoy Color"]
total_cib = 0.0
price_list = []

def percentile(sorted_data, percent):
    """Compute percentile with linear interpolation. Expects sorted_data to be non-empty and sorted.

    percent is in [0,100]."""
    if not sorted_data:
        return None
    k = (len(sorted_data) - 1) * (percent / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_data[int(k)]
    d0 = sorted_data[f] * (c - k)
    d1 = sorted_data[c] * (k - f)
    return d0 + d1

for product in product_values:
    url = f"https://www.pricecharting.com/game/{product}"
    driver.get(url)
    time.sleep(5)
    # if cloudflare wait

    try:
        console = driver.find_element(By.ID, "product_name").find_element(By.TAG_NAME, "a")
        console = console.text.strip()
        if console in cartridge:
            div = driver.find_element(By.ID, "used_price")
        else:
            div = driver.find_element(By.ID, "complete_price")
        child_div = div.find_element(By.CLASS_NAME, "price")
        price_text = child_div.text.strip()
        print(price_text)
        # Parsing dollar_string
        parsed_num = float(re.sub(r'[\$,]', '', price_text))
        print(f"'{price_text}' parsed as float: {parsed_num}")
        total_cib = total_cib + parsed_num
        price_list.append(parsed_num)
    except Exception as e:
        print(f"oof ({product}): {e}")

print(f"Total CIB value: {total_cib}")

# --- Statistics & histogram ---
if price_list:
    sorted_prices = sorted(price_list)
    mean_val = statistics.mean(sorted_prices)
    median_val = statistics.median(sorted_prices)
    p25 = percentile(sorted_prices, 25)
    p75 = percentile(sorted_prices, 75)
    p90 = percentile(sorted_prices, 90)
    p95 = percentile(sorted_prices, 95)
    under_30 = sum(1 for p in sorted_prices if p < 30)

    print("\nPrice summary:")
    print(f"Count: {len(sorted_prices)}")
    print(f"Mean: ${mean_val:.2f}")
    print(f"Median: ${median_val:.2f}")
    print(f"25th percentile: ${p25:.2f}")
    print(f"75th percentile: ${p75:.2f}")
    print(f"90th percentile: ${p90:.2f}")
    print(f"95th percentile: ${p95:.2f}")
    print(f"Number under $30: {under_30}")

    # Histogram
    try:
        plt.figure(figsize=(10, 6))
        plt.hist(sorted_prices, bins='auto', edgecolor='black')
        plt.xlabel('Price (USD)')
        plt.ylabel('Count')
        plt.title('Histogram of CIB/Used Prices')
        plt.grid(axis='y', alpha=0.75)
        plt.tight_layout()
        plt.savefig('cib_prices_histogram.png')
        print("Saved histogram to cib_prices_histogram.png")
        try:
            plt.show()
        except Exception:
            pass
    except Exception as e:
        print(f"Could not generate histogram: {e}")
else:
    print("No prices collected; histogram and statistics not generated.")

driver.quit()