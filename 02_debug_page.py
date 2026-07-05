from playwright.sync_api import sync_playwright
import time

def debug_page():
    url = "https://app.powerbi.com/view?r=eyJrIjoiYzM4MDhiMjMtNmVkNC00ZGEyLWI1MWEtN2U2YmY4NjJiOTUxIiwidCI6IjgzZTljYmEzLThmZmMtNDYyZi1iYTJlLTBjZWNlYzIxOWRjZSJ9&pageName=085c4ce09989e9a54b30"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page()
        
        print(f"Navigating to {url}...")
        page.goto(url)
        page.wait_for_load_state("networkidle")
        time.sleep(5)
        
        # Snapshot 1: Initial Load
        page.screenshot(path="debug_initial_load.png")
        print("Snapshot 1 saved: debug_initial_load.png")
        
        # Print valid buttons
        buttons = page.locator("button").all_inner_texts()
        print("Buttons found on page:", buttons[:20]) # Print first 20
        
        # Try to find 'Registros'
        registros = page.locator("text=Registros")
        print(f"Count of 'text=Registros': {registros.count()}")
        
        if registros.count() > 0:
            print("Clicking 'Registros'...")
            registros.first.click()
            time.sleep(5)
            page.screenshot(path="debug_after_click.png")
            print("Snapshot 2 saved: debug_after_click.png")
        else:
            print("'Registros' text not found.")
            
        # Check for title
        title = page.locator("text=Registros Lançados")
        print(f"Title 'Registros Lançados' visible? {title.is_visible()}")

        browser.close()

if __name__ == "__main__":
    debug_page()
