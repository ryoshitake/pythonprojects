import time
from playwright.sync_api import sync_playwright

def inspect_structure():
    url = "https://app.powerbi.com/view?r=eyJrIjoiYzM4MDhiMjMtNmVkNC00ZGEyLWI1MWEtN2U2YmY4NjJiOTUxIiwidCI6IjgzZTljYmEzLThmZmMtNDYyZi1iYTJlLTBjZWNlYzIxOWRjZSJ9&pageName=085c4ce09989e9a54b30"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False) # Headless False to see it
        context = browser.new_context(viewport={'width': 1900, 'height': 1200})
        page = context.new_page()
        
        print(f"Navigating to {url}...")
        page.goto(url)
        page.wait_for_load_state("networkidle")
        time.sleep(15) 

        # Scan frames
        print("Scanning frames...")
        target_frame = None
        for frame in page.frames:
            content = frame.content()
            if "Registros" in content and "Taxas" in content:
                print(f"Found Nav/Main Frame: {frame.name}")
                target_frame = frame
                break
        
        if not target_frame:
            target_frame = page
            print("Using Page as context.")

        # Click Registros
        try:
             btns = target_frame.get_by_role("button", name="Registros")
             if btns.count() > 0:
                 btns.last.click()
                 print("Clicked Registros")
                 time.sleep(10) # Wait for load
             else:
                 print("Button not found")
        except Exception as e:
            print(e)
            
        # Re-scan for Grid
        grid_frame = None
        for frame in page.frames:
            # Check for grid role
            if frame.locator('div[role="grid"]').count() > 0:
                grid_frame = frame
                print(f"Found Grid in frame: {frame.name}")
                break
        
        if grid_frame:
            # Snapshot
            print("Capturing snapshot of Grid Frame...")
            page.screenshot(path="debug_grid_view.png")
            with open("debug_frame_content.html", "w", encoding="utf-8") as f:
                f.write(grid_frame.content())
            print("Saved debug_frame_content.html and debug_grid_view.png")
        else:
            print("Grid frame NOT found.")
            page.screenshot(path="debug_no_grid.png")

        browser.close()

if __name__ == "__main__":
    inspect_structure()
