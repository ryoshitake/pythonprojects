from bs4 import BeautifulSoup

def analyze():
    with open("debug_frame_content.html", "r", encoding="utf-8") as f:
        html = f.read()
    
    soup = BeautifulSoup(html, 'html.parser')
    
    with open("04_output.txt", "w", encoding="utf-8") as out:
        out.write(f"--- Searching for Grid ---\n")
        grids = soup.select('div[role="grid"]')
        out.write(f"Found {len(grids)} grids.\n")
        
        for i, grid in enumerate(grids):
            out.write(f"\nGrid {i} Structure:\n")
            out.write(f"  Classes: {grid.get('class', [])}\n")
            
            # Check for rows
            rows = grid.select('div[role="row"]')
            out.write(f"  Direct role='row' count: {len(rows)}\n")
            
            # Check for nested rows (deep)
            deep_rows = grid.find_all(attrs={"role": "row"})
            out.write(f"  Deep role='row' count: {len(deep_rows)}\n")
            
            # Check text sample
            text = grid.get_text()[:200].replace("\n", " ")
            out.write(f"  Text Sample: {text}\n")
            
            # Check for column headers
            headers = grid.select('div[role="columnheader"]')
            out.write(f"  Header count: {len(headers)}\n")

    print("Output saved to 04_output.txt")


if __name__ == "__main__":
    analyze()
