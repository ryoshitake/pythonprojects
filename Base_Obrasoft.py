from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from office365.sharepoint.client_context import ClientContext
from office365.runtime.auth.user_credential import UserCredential
import os

import time

# CHROME CONFIGURATION (before opening the driver)

download_dir = r"C:\Download"  # Temporary download folder
dest_dir = r"G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects"
dest_file_name = "base_obrasoft_updated.xlsx"  # Final file name

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-gpu")   # Avoids graphical issues
options.add_argument("--window-size=1920,1080")  # Sets virtual resolution



prefs = {
    "download.default_directory": download_dir,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "safebrowsing.enabled": True
}
options.add_experimental_option("prefs", prefs)


driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 60)
actions = ActionChains(driver)


# ==============================================================
# MAIN CONTEXT (NO IFRAMES)
# ==============================================================

driver.get("https://app.powerbi.com/view?r=eyJrIjoiOTBiZjA1YWItYTUyZi00YmQzLWI1NWMtZDc0ZDlhYTJhNjJlIiwidCI6IjQyZDE0MDEwLTgzZWEtNGRjMi1hZDg2LTFiNjAyMTAyZjJlMyJ9")

# ===============================================================
# ENTER CORPORATE EMAIL
# ===============================================================

email = wait.until(EC.element_to_be_clickable((By.ID, "email")))
email.send_keys("rogerio.yoshitake@jsl.com.br")
driver.find_element(By.ID, "submitBtn").click()
 
time.sleep(2)
 
senha = wait.until(EC.element_to_be_clickable((By.ID, "passwordInput")))
senha.send_keys("Rhy182609*/")
driver.find_element(By.ID, "submitButton").click()
 
time.sleep(2)
 
wait.until(EC.element_to_be_clickable((By.ID, "idSIButton9"))).click()
wait.until(EC.element_to_be_clickable((By.ID, "idSIButton9"))).click()


# =================================================================

time.sleep(2)
driver.switch_to.default_content()
print("🌐 Context: Main DOM (no iframe)")

# WAIT FOR THE REPORT TO LOAD

wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Filtros')]")))
print("✅ Report loaded.")

# FIND THE VISUAL(S)

visuais = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".visualContainerHost, .visualContainer")))
print(f"🔍 {len(visuais)} visuals detected.")

clicou = False

time.sleep(4)

for i, visual in enumerate(visuais):
    try:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", visual)
        time.sleep(3)

        actions.move_to_element_with_offset(visual, 50, 50).perform()
        time.sleep(2)

        tres_pontos = visual.find_element(
            By.CSS_SELECTOR,
            "button[title='Mais opções'], button[aria-label='Mais opções'], button[title='More options'], button[aria-label='More options']"
        )

        driver.execute_script("arguments[0].click();", tres_pontos)
        print(f"✅ Clicked on the three dots of visual {i+1}")

        overlay = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.cdk-overlay-container")))
        print("✅ Power BI overlay detected.")

        exportar = overlay.find_element(By.CSS_SELECTOR, "button[data-testid='pbimenu-item.Exportar dados']")
        driver.execute_script("arguments[0].click();", exportar)
        print("✅ Clicked on 'Export data'.")

        # CLICKS THE FINAL "EXPORT" BUTTON

        export_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='export-btn']"))
        )
        driver.execute_script("arguments[0].click();", export_button)
        print("✅ Final 'Export' button clicked successfully.")

        clicou = True
        break

    except (NoSuchElementException, TimeoutException, ElementClickInterceptedException) as e:
        print(f"⚠️ Visual {i+1}: button ⋯ did not appear or error clicking ({e.__class__.__name__})")
        continue

if not clicou:
    print("❌ No visual with export option found.")

# WAIT FOR DOWNLOAD TO COMPLETE

timeout = 120
start_time = time.time()
baixado = None

while time.time() - start_time < timeout:
    arquivos = [f for f in os.listdir(download_dir) if f.endswith(".xlsx") or f.endswith(".csv")]
    arquivos = [f for f in arquivos if not f.endswith(".crdownload")]
    if arquivos:
        arquivos.sort(key=lambda f: os.path.getmtime(os.path.join(download_dir, f)), reverse=True)
        baixado = arquivos[0]
        break
    time.sleep(2)

if not baixado:
    raise Exception("❌ Download not completed.")

# Path of the downloaded file
src_path = os.path.join(download_dir, baixado)
dest_path = os.path.join(dest_dir, dest_file_name)

# OVERWRITES THE FILE IN SHAREPOINT FOLDER

if os.path.exists(dest_path):
    print(f"⚠️ Existing file will be overwritten: {dest_path}")

os.replace(src_path, dest_path)  # Overwrites the old file
print(f"✅ File saved and overwritten successfully at: {dest_path}")


time.sleep(20)
driver.quit()