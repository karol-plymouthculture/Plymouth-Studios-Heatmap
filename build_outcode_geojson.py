import pandas as pd
import requests
from shapely.geometry import Point, mapping
import geopandas as gpd
from tqdm import tqdm

# 1) load & normalize
df = pd.read_csv(
    "studio.data.csv",
    usecols=["Listings", "Organisations count", "Studios count", "Postcode"],
    skip_blank_lines=True,
)

# Remove entirely empty/summary rows
if "Postcode" not in df.columns:
    raise SystemExit("Postcode column not found - check CSV header")

# Parse outcode (PL1, PL2, PL4, etc.)
df = df.dropna(subset=["Postcode"]).copy()
df["postcode"] = df["Postcode"].astype(str).str.strip().str.upper()
df["outcode"] = df["postcode"].str.split().str[0]

# 2) coordinate lookup via API

def get_latlon(pc):
    url = f"https://api.getthedata.com/postcode/{pc}"
    try:
        js = requests.get(url, timeout=10).json()
    except Exception as e:
        print("ERROR request", pc, e)
        return None
    if js.get("status") != "match":
        return None
    d = js["data"]
    return float(d["latitude"]), float(d["longitude"])

lonlat_cache = {}
for pc in tqdm(df["postcode"].unique(), desc="Lookup coordinates"):
    lonlat_cache[pc] = get_latlon(pc)

# assign coords
coord_series = df["postcode"].map(lonlat_cache)

# remove missing
df = df[coord_series.notna()].copy()
df[["lat", "lon"]]=pd.DataFrame(coord_series.tolist(), index=df.index)

# 3) collapse by outcode and create hull polygons
features = []
for outcode, group in df.groupby("outcode"):
    pts = [Point(lon, lat) for lat, lon in group[["lat", "lon"]].values]
    if len(pts) == 1:
        poly = pts[0].buffer(0.002)
    else:
        poly = gpd.GeoSeries(pts).unary_union.convex_hull

    totals = group.agg(
        studios_count=("Studios count", "sum"),
        organisations=("Organisations count", "sum"),
        listings=("Listings", "count"),
    )

    features.append({
        "type": "Feature",
        "properties": {
            "outcode": outcode,
            "studios_count": int(totals["studios_count"]),
            "organisations": int(totals["organisations"]),
            "listings": int(totals["listings"]),
        },
        "geometry": mapping(poly),
    })

geojson = {"type": "FeatureCollection", "features": features}

import json
with open("postcodes_geojson.json", "w") as f:
    json.dump(geojson, f, indent=2)

print("Saved postcodes_geojson.json with", len(features), "outcodes")
