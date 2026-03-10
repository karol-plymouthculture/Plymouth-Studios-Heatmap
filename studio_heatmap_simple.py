import pandas as pd
import requests
import folium
from branca.colormap import linear

# 1) load and normalize data
input_csv = "studio.data.csv"
df = pd.read_csv(
    input_csv,
    usecols=["Listings", "Organisations count", "Studios count", "Postcode"],
    skip_blank_lines=True,
)

df = df.dropna(subset=["Postcode"]).copy()
df["postcode"] = df["Postcode"].astype(str).str.strip().str.upper()
df["outcode"] = df["postcode"].str.split().str[0]

# 2) get coordinates per full postcode (cache)

def get_latlon(pc):
    url = f"https://api.getthedata.com/postcode/{pc}"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    j = r.json()
    if j.get("status") != "match":
        return None
    d = j["data"]
    return float(d["latitude"]), float(d["longitude"])

cache = {}
for pc in df["postcode"].unique():
    if pc in cache:
        continue
    try:
        cache[pc] = get_latlon(pc)
    except Exception as exc:
        print("WARN: postcode", pc, "failed:", exc)
        cache[pc] = None

coords = df["postcode"].map(cache)
df = df[coords.notna()].copy()
if df.empty:
    raise SystemExit("No valid postcodes with coordinates")

df[["lat", "lon"]] = pd.DataFrame(coords.tolist(), index=df.index)

# 3) aggregate by outcode
agg = df.groupby("outcode").agg(
    studios_count=("Studios count", "sum"),
    organisations=("Organisations count", "sum"),
    listings=("Listings", "count"),
    lat_mean=("lat", "mean"),
    lon_mean=("lon", "mean"),
    lat_std=("lat", "std"),
    lon_std=("lon", "std"),
).reset_index()

# 4) map design
center = [50.3755, -4.1427]
m = folium.Map(location=center, zoom_start=11, tiles="CartoDB positron")

mins = agg["studios_count"].min()
maxs = agg["studios_count"].max()
colormap = linear.YlOrRd_09.scale(mins, maxs)
colormap.caption = "Studios count"

for _, r in agg.iterrows():
    radius = max(6, min(35, (r.studios_count / maxs) * 40))
    folium.CircleMarker(
        location=(r.lat_mean, r.lon_mean),
        radius=radius,
        color="black",
        fill=True,
        fill_color=colormap(r.studios_count),
        fill_opacity=0.8,
        popup=(
            f"<strong>{r.outcode}</strong><br>"
            f"Studios: {int(r.studios_count)}<br>"
            f"Organisations: {int(r.organisations)}<br>"
            f"Listings: {int(r.listings)}"
        ),
        tooltip=f"{r.outcode} ({int(r.studios_count)} studios)",
    ).add_to(m)

colormap.add_to(m)

out_html = "plymouth_studio_heatmap_simple.html"
m.save(out_html)
print("Created", out_html)
