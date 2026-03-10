# Plymouth Studios outcode heatmap

This folder provides a reproducible pipeline to turn studio data into an interactive Plymouth map by outward postcode (`PL1`, `PL2`, etc.).

## Files

- `studio.data.csv`: source input (organisation, organisations count, studios count, full postcode).
- `build_outcode_geojson.py`: reads `studio.data.csv`, calls `api.getthedata.com/postcode/<full>`, and builds `postcodes_geojson.json` by convex hull polygons.
- `studio_heatmap.py`: reads `postcodes_geojson.json`, draws a Folium choropleth, and creates `plymouth_studio_heatmap.html`.
- `requirements.txt`: Python dependencies.

## Usage

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run boundary builder:

```bash
python build_outcode_geojson.py
```

3. Create the interactive map:

```bash
python studio_heatmap.py
```

4. Open `plymouth_studio_heatmap.html` in your browser.

## Notes

- The result is based on your dataset coordinates, not standard postal boundaries.
- For higher precision, replace `postcodes_geojson.json` with official postcode district polygon data from ONS or Ordnance Survey.

## Online data sources

- https://api.getthedata.com/postcode/<postcode>
- https://postcodes.io
- ONS open geography (for official boundaries)
