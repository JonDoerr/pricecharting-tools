import re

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
        print(child_div.text)
        # Parsing dollar_string
        parsed_num = float(re.sub(r'[\$,]', '', child_div.text))
        print(f"'{child_div.text}' parsed as float: {parsed_num}")
        total_cib = total_cib + parsed_num
    except:
        print("oof")

print(total_cib)

driver.quit()