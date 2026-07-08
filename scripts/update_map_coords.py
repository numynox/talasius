#!/usr/bin/env python3
import urllib.request
import urllib.parse
import json
import re
import time
import os
import sys

# CALIBRATION DATA
# To make the automatic placement work perfectly on a curved map projection,
# you need AT LEAST 6 reference cities whose exact pixel X and Y coordinates 
# on the SVG map are known.
# Open europe.svg in an editor (like Inkscape or Figma) or inspect the generated site
# to find the precise pixel coordinates for these cities.
CALIBRATION = {
    "stockholm": {"x": 357, "y": 221, "lat": 59.334591, "lon": 18.063240},
    "palermo": {"x": 338, "y": 486, "lat": 38.116669, "lon": 13.366667},
    "london": {"x": 225, "y": 312, "lat": 51.509865, "lon": -0.118092},
    "brescia": {"x": 306, "y": 396, "lat": 45.541553, "lon": 10.211802},
    "leeds": {"x": 220, "y": 284, "lat": 53.801277, "lon": -1.548567},
    "vienna": {"x": 358, "y": 358, "lat": 48.210033, "lon": 16.363449},
    "copenhagen": {"x": 322, "y": 270, "lat": 55.676098, "lon": 12.568337},
}

def geocode(city_name):
    print(f"Geocoding {city_name}...")
    url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(city_name)}&format=json&limit=1"
    req = urllib.request.Request(url, headers={'User-Agent': 'TalasiusMapUpdater/1.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            if data:
                time.sleep(1) # Respect Nominatim rate limits (1 req/s)
                return float(data[0]['lon']), float(data[0]['lat'])
    except Exception as e:
        print(f"  Error: {e}")
    return None, None

def gaussian_elimination(A, b):
    n = len(A)
    M = [row[:] + [val] for row, val in zip(A, b)]
    for i in range(n):
        pivot_row = max(range(i, n), key=lambda r: abs(M[r][i]))
        if abs(M[pivot_row][i]) < 1e-10:
            raise ValueError("Singular matrix, cannot solve. Calibration points may be collinear or insufficient.")
        M[i], M[pivot_row] = M[pivot_row], M[i]
        pivot = M[i][i]
        for j in range(i, n + 1):
            M[i][j] /= pivot
        for k in range(n):
            if k != i:
                factor = M[k][i]
                for j in range(i, n + 1):
                    M[k][j] -= factor * M[i][j]
    return [M[i][n] for i in range(n)]

def solve_least_squares(pts):
    """
    Solves for the quadratic transformation matrix mapping (lon, lat) to (x, y)
    using ordinary least squares. Requires at least 6 calibration points.
    """
    N = len(pts)
    if N < 6:
        raise ValueError("Need at least 6 calibration points for quadratic fit.")
        
    features = []
    X = []
    Y = []
    for p in pts:
        lon, lat = p['lon'], p['lat']
        features.append([1, lon, lat, lon**2, lat**2, lon*lat])
        X.append(p['x'])
        Y.append(p['y'])
        
    ATA = [[sum(features[k][i] * features[k][j] for k in range(N)) for j in range(6)] for i in range(6)]
    ATX = [sum(features[k][i] * X[k] for k in range(N)) for i in range(6)]
    ATY = [sum(features[k][i] * Y[k] for k in range(N)) for i in range(6)]
    
    coeff_x = gaussian_elimination(ATA, ATX)
    coeff_y = gaussian_elimination(ATA, ATY)
    
    return coeff_x, coeff_y

def project(lon, lat, transform):
    coeff_x, coeff_y = transform
    f = [1, lon, lat, lon**2, lat**2, lon*lat]
    x = sum(c * val for c, val in zip(coeff_x, f))
    y = sum(c * val for c, val in zip(coeff_y, f))
    return round(x, 1), round(y, 1)

def main():
    force_recalc = "--force" in sys.argv
    if force_recalc:
        print("Force mode enabled: Recalculating coordinates for ALL cities...")

    pts = list(CALIBRATION.values())
    try:
        transform = solve_least_squares(pts)
    except ValueError as e:
        print(f"Calibration Error: {e}")
        return

    # Find map_config.toml relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    toml_path = os.path.join(script_dir, "..", "data", "map_config.toml")
    
    if not os.path.exists(toml_path):
        print(f"Error: Could not find {toml_path}")
        return

    with open(toml_path, "r") as f:
        content = f.read()

    # Find all cities
    city_matches = re.finditer(r'\[cities\.([^\]]+)\]', content)
    cities_found = [match.group(1) for match in city_matches]

    updated_content = content
    changes_made = False

    for city in cities_found:
        block_pattern = r'(\[cities\.' + re.escape(city) + r'\][\s\S]*?)(?=\[cities\.|$)'
        block_match = re.search(block_pattern, updated_content)
        if not block_match:
            continue
        
        block = block_match.group(1)
        
        has_x = re.search(r'^\s*x\s*=', block, re.MULTILINE)
        has_y = re.search(r'^\s*y\s*=', block, re.MULTILINE)
        
        # Check if x and y exist in the block for this city
        if force_recalc or not has_x or not has_y:
            lon, lat = geocode(city)
            if lon is not None and lat is not None:
                x, y = project(lon, lat, transform)
                print(f"  Mapped {city} -> x: {x}, y: {y}")
                
                # Strip old x and y if they exist
                clean_block = re.sub(r'^\s*x\s*=.*$\n?', '', block, flags=re.MULTILINE)
                clean_block = re.sub(r'^\s*y\s*=.*$\n?', '', clean_block, flags=re.MULTILINE)
                
                # Append x and y to block
                new_block = clean_block.rstrip() + f"\n  x = {x}\n  y = {y}\n\n"
                updated_content = updated_content.replace(block, new_block)
                changes_made = True
            else:
                print(f"  Could not find coords for {city}")

    if changes_made:
        with open(toml_path, "w") as f:
            f.write(updated_content)
        print("Successfully updated map_config.toml with new coordinates!")
        
        # Read the file again to calculate the bounding box based on the latest coordinates
        with open(toml_path, "r") as f:
            updated_content = f.read()

    # Calculate bounding box for all cities
    all_x = []
    all_y = []
    
    # We parse the updated_content again to find all x and y
    for city in cities_found:
        block_pattern = r'(\[cities\.' + re.escape(city) + r'\][\s\S]*?)(?=\[cities\.|$)'
        block_match = re.search(block_pattern, updated_content)
        if block_match:
            block = block_match.group(1)
            x_match = re.search(r'^\s*x\s*=\s*([-\d.]+)', block, re.MULTILINE)
            y_match = re.search(r'^\s*y\s*=\s*([-\d.]+)', block, re.MULTILINE)
            if x_match and y_match:
                all_x.append(float(x_match.group(1)))
                all_y.append(float(y_match.group(1)))
                
    if all_x and all_y:
        BUFFER = 50
        ORIGINAL_W = 680
        ORIGINAL_H = 520
        
        min_x = max(0, min(all_x) - BUFFER)
        min_y = max(0, min(all_y) - BUFFER)
        max_x = min(ORIGINAL_W, max(all_x) + BUFFER)
        max_y = min(ORIGINAL_H, max(all_y) + BUFFER)
        
        vb_w = max_x - min_x
        vb_h = max_y - min_y
        
        print(f"Calculated ViewBox: {min_x} {min_y} {vb_w} {vb_h}")
        
        # We will write/update a [viewbox] section at the top of the TOML
        vb_section = f"\n[viewbox]\n  x = {min_x}\n  y = {min_y}\n  w = {vb_w}\n  h = {vb_h}\n"
        
        if '[viewbox]' in updated_content:
            # Replace existing viewbox section
            updated_content = re.sub(r'\[viewbox\][\s\S]*?(?=\[|$)', vb_section, updated_content, count=1)
        else:
            # Prepend
            updated_content = vb_section + "\n" + updated_content
            
        with open(toml_path, "w") as f:
            f.write(updated_content)
        print("Updated map_config.toml with viewbox cropping data!")
    else:
        print("No missing coordinates found, but checked viewbox.")

if __name__ == "__main__":
    main()
