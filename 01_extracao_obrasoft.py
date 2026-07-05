import time
import re
from playwright.sync_api import sync_playwright
import pandas as pd
from bs4 import BeautifulSoup
import os

def extract_obrasoft_data():
    # URL provided
    url = "https://app.powerbi.com/view?r=eyJrIjoiYzM4MDhiMjMtNmVkNC00ZGEyLWI1MWEtN2U2YmY4NjJiOTUxIiwidCI6IjgzZTljYmEzLThmZmMtNDYyZi1iYTJlLTBjZWNlYzIxOWRjZSJ9&pageName=085c4ce09989e9a54b30"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1900, 'height': 1200})
        page = context.new_page()
        
        print(f"Navigating to {url}...")
        page.goto(url)
        page.wait_for_load_state("networkidle")
        time.sleep(10) # Give extra time for frames to initially load

        # ---------------------------------------------------------
        # 0. FRAME DETECTION
        # ---------------------------------------------------------
        print("Searching for the correct frame...")
        main_frame = None
        
        # Iterate to find the frame capable of navigation
        for frame in page.frames:
            try:
                # Look for "Home", "Registros", etc in the frame content
                content = frame.content()
                if "Registros" in content and "Taxas" in content: 
                    main_frame = frame
                    print(f"Found navigation frame: {frame.name or frame.url}")
                    break
            except:
                pass
        
        if not main_frame:
            # Maybe the default page is the frame (rare for PBI Embed)
            print("Warning: Navigation frame not found. Using main page.")
            main_frame = page
        else:
            print("Switched context to detected iframe.")

        frame_context = main_frame
        
        # ---------------------------------------------------------
        # 1. NAVIGATION TO "REGISTROS"
        # ---------------------------------------------------------
        print("Ensuring 'Registros' page is active...")
        try:
             # We want the sidebar button. 
             # usually distinct from the title text.
             # Debugging showed it's in a list of buttons.
             
             # Locate all buttons with text "Registros"
             btns = frame_context.get_by_role("button", name="Registros")
             count = btns.count()
             print(f"Found {count} buttons named 'Registros'.")
             
             if count > 0:
                 # Usually the sidebar button is clickable and visible.
                 # If multiple, the LAST one in the sidebar list is often the specific page 
                 # (Power BI Sidebars render top-to-bottom).
                 target_btn = btns.last
                 target_btn.scroll_into_view_if_needed()
                 target_btn.click()
                 time.sleep(5)
                 print("Clicked 'Registros' button.")
             else:
                 print("'Registros' button not found via role. Trying text selector...")
                 frame_context.locator("text=Registros").last.click()
                 time.sleep(5)

             # Verify Title "Registros Lançados"
             print("Verifying page title 'Registros Lançados'...")
             try:
                 # Check for the text anywhere in the frame
                 # "Registros Lançados" is the report title
                 try:
                     frame_context.get_by_text("Registros Lançados").first.wait_for(state="visible", timeout=10000)
                     print("Confirmed: On 'Registros Lançados' page.")
                 except:
                     print("Warning: Title 'Registros Lançados' not found, determining page state by filters...")
             except Exception as e:
                  print(f"Title check warning: {e}")

        except Exception as e:
            print(f"Nav Error: {e}")

        # ---------------------------------------------------------
        # 1.5 RE-ACQUIRE FRAME (Important if Nav changed context)
        # ---------------------------------------------------------
        print("Re-scanning for active data frame...")
        data_frame = None
        time.sleep(5) # Wait for render
        
        for frame in page.frames:
            try:
                # Look for Grid or Filter Pane
                if frame.locator('div[role="grid"]').count() > 0 or "Data de início" in frame.content():
                    data_frame = frame
                    print(f"Found Data Frame: {frame.name or frame.url}")
                    break
            except:
                pass
        
        if data_frame:
            frame_context = data_frame
            print("Switched to Data Frame context.")
        else:
            print("Warning: Could not find specific Data Frame. Staying on Nav Frame.")

        # ---------------------------------------------------------
        # 2. APPLY FILTERS
        # ---------------------------------------------------------
        print("Handling filters...")
        try:
            # 2.1 Open Filter Pane
            # Look for button in frame
            filter_toggle = frame_context.locator("button[aria-label='Filtros'], .filterPane-toggle-button").first
            
            pane_open = False
            # Check if input visible
            if frame_context.locator("input[aria-label*='Data de início']").count() > 0:
                 if frame_context.locator("input[aria-label*='Data de início']").first.is_visible():
                     print("Filter pane already open.")
                     pane_open = True
            
            if not pane_open:
                print("Clicking 'Filtros'...")
                if filter_toggle.count() > 0:
                    filter_toggle.click()
                    time.sleep(3)
                    # Check again
                    if frame_context.locator("input[aria-label*='Data de início']").count() > 0:
                        pane_open = True
                        print("Filter pane opened.")
                else:
                    print("Filter toggle button not found.")

            if pane_open:
                # 2.2 Set Dates
                # Clear existing? - PBI inputs are tricky. Better to just fill.
                start_input = frame_context.locator("input[aria-label*='Data de início']").first
                end_input = frame_context.locator("input[aria-label*='Data de término']").first
                
                if start_input.is_visible():
                    start_input.click() # Focus
                    start_input.fill("01/12/2025")
                    page.keyboard.press("Enter") # Use page.keyboard
                    print("Set Start Date: 01/12/2025")
                    time.sleep(1)

                if end_input.is_visible():
                    end_input.click()
                    end_input.fill("31/12/2025")
                    page.keyboard.press("Enter") # Use page.keyboard
                    print("Set End Date: 31/12/2025")
                    time.sleep(5) # Allow data to load

                # Close pane to maximize screen
                if filter_toggle.count() > 0:
                    filter_toggle.click()
                    time.sleep(2)
            else:
                 print("Could not access date inputs. Filtering failed.")

        except Exception as e:
            print(f"Filter Error: {e}")

        # ---------------------------------------------------------
        # 3. SCRAPE (Vertical + Horizontal)
        # ---------------------------------------------------------
        print("Starting Scrape...")
        
        # Grid locator - Use the specific class found in diagnosis
        grid_loc = frame_context.locator('div.interactive-grid[role="grid"]')
        
        if grid_loc.count() == 0:
             print("Interactive Grid not found! Trying generic grid...")
             grid_loc = frame_context.locator('div[role="grid"]')
        
        if grid_loc.count() == 0:
             print("No grid found. Aborting.")
             return

        # If multiple, Grid 2 in diagnosis was the target. 
        # But 'interactive-grid' likely filters out the small-multiples.
        grid = grid_loc.first 
        grid.focus()
        page.keyboard.press("Control+Home") # Use page.keyboard
        time.sleep(2)

        all_data = []
        seen_ids = set()
        
        max_v = 150
        no_new_data = 0
        
        for v in range(max_v):
            # Horizontal Scan
            page.keyboard.press("Home") # Use page.keyboard
            time.sleep(0.5)
            
            row_map = {} # visual_index -> dict
            
            max_h = 25
            for h in range(max_h):
                # Snapshot
                html = frame_context.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # Find the specific grid in the soup
                # We need to find the same grid we focused on
                # Look for interactive-grid
                target_grid = soup.select_one('div.interactive-grid[role="grid"]')
                if not target_grid:
                    target_grid = soup.select_one('div[role="grid"]') # Fallback
                
                if not target_grid:
                    print("Snapshot grid not found.")
                    continue

                # Headers
                headers = [h.get_text(strip=True) for h in target_grid.select('div[role="columnheader"]')]
                
                # Rows - STRICTLY inside target_grid
                rows = target_grid.select('div[role="row"]')
                # Filter out headers
                rows = [r for r in rows if 'column-headers' not in r.get('class', [])]
                
                # Parse visible
                for idx, r_html in enumerate(rows):
                    cells = r_html.select('.pivotTableCellWrap, .ui-grid-cell-contents, div[role="gridcell"]')
                    vals = [c.get_text(strip=True) for c in cells]
                    
                    if idx not in row_map:
                        row_map[idx] = {}
                    
                    # Map to headers
                    for i, val in enumerate(vals):
                        if i < len(headers):
                            col_name = headers[i]
                            row_map[idx][col_name] = val
                
                # Scroll Right
                can_scroll = frame_context.evaluate("""
                    () => {
                        const el = document.querySelector('.mid-viewport .scrollable-cells-viewport, .bodyCells > div, .ui-grid-viewport');
                        if (!el) return false;
                        if (el.scrollLeft + el.clientWidth >= el.scrollWidth - 2) return false;
                        el.scrollBy(500, 0);
                        return true;
                    }
                """)
                if not can_scroll:
                    break
                time.sleep(0.5)
            
            # Aggregate rows from this vertical step
            added_count = 0
            for idx, data in row_map.items():
                if not data: continue
                
                # ID Key
                key = str(data.get('ID', tuple(data.values())))
                
                if key not in seen_ids:
                    seen_ids.add(key)
                    all_data.append(data)
                    added_count += 1
            
            print(f"V-Scroll {v}: Added {added_count}. Total: {len(all_data)}")
            
            if added_count == 0:
                no_new_data += 1
                if no_new_data >= 3:
                     print("Finished.")
                     break
            else:
                no_new_data = 0
            
            # V-Scroll
            page.keyboard.press("PageDown")
            time.sleep(1)

        browser.close()
        
        # Save
        if all_data:
            df = pd.DataFrame(all_data)
            
            # Sort columns if requested
            col_order = ["ID", "Link", "Data Ocorrência", "UnidadePreenchimento", "Unidade", "Horário", "Local", 
                               "Envolvido", "Nome Colaborador Próprio", "Tipo Evento", "Houve Impacto Ambiental", "Cliente", 
                               "Empresa", "Descrição resumida", "Ocorrência", "Tipo", "Nível da Ocorrência", "Resultado", 
                               "Tipo de Ocorrência", "Centro de Custo", "Seguimento", "Diretoria", "Danos Totais", "Condições do Local", 
                               "Condições do Clima", "Líder Imediato", "Gerência da Operação", "Contribuição", "Equipamento(s) Envolvido(s)"]
            
            # smart reindex
            existing = [c for c in col_order if c in df.columns]
            others = [c for c in df.columns if c not in col_order]
            df = df[existing + others]
            
            final_path = r"g:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects\Registros_Obrasoft.xlsx"
            df.to_excel(final_path, index=False)
            print(f"Saved {len(df)} rows to {final_path}")
        else:
            print("No data found to save.")

if __name__ == "__main__":
    extract_obrasoft_data()
