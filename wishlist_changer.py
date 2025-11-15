from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time

# ----------------------------
# CONFIGURE SELENIUM
# ----------------------------
chrome_options = Options()
chrome_options.add_argument("--start-maximized")

# Update the path to your ChromeDriver if needed
driver = webdriver.Chrome(options=chrome_options)

# ----------------------------
# OPEN WEBSITE
# ----------------------------
url = "https://www.pricecharting.com/wishlist?user=escgznkjr743gktty2hldjqtpi&sort=name&category=video-games"  # <<--- CHANGE THIS
driver.get(url)

time_to_sleep = 30
for i in range(0,time_to_sleep):
    print(f"sleeping {time_to_sleep - i} seconds remaining")
    time.sleep(1)

# ----------------------------
# SELECT "CIB" IN ALL DROPDOWNS
# ----------------------------


list_of_cartridge_consoles = [1, 2, 4, 17, 13, 49]  # GBA, N64, NES, SNES, GB
numbers_list = list(range(1, 101))
numbers_list.append(80178)  # Switch 2 has a high number


for id in numbers_list:
    url = f"https://www.pricecharting.com/wishlist?user=escgznkjr743gktty2hldjqtpi&sort=name&category=video-games&consoleUid=G{id}"
    driver.get(url)
    time.sleep(1) # load page

    # Set to CIB except for cartridge
    dropdowns = driver.find_elements(By.NAME, "condition-id")
    for dd in dropdowns:
        try:
            select = Select(dd)
            if id in list_of_cartridge_consoles:
                select.select_by_visible_text("Item only")
            else:
                select.select_by_visible_text("CIB")
            print("Selected CIB in a dropdown.")
        except Exception as e:
            print("Could not select in a dropdown:", e)

    # Uncheck email
    emails = driver.find_elements(By.NAME, "emails")
    for email in emails:
        try:
            is_checked = email.get_attribute("checked")
            if is_checked == "true" or is_checked == "checked":
                print("Checkbox is checked.")
                email.click()
            else:
                print("Checkbox is not checked.")
        except Exception as e:
            print("Could not click", e)




# ----------------------------
# FINISH
# ----------------------------
time.sleep(3)
driver.quit()
