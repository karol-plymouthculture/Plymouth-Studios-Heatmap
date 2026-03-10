import geopandas as gpd
import folium
from branca.colormap import linear

# 1) load outcode GeoJSON produced by build_outcode_geojson.py
geojson_path = "postcodes_geojson.json"
gdf = gpd.read_file(geojson_path)

# 2) define base map
m = folium.Map(location=[50.3755, -4.1427], zoom_start=11, tiles="CartoDB positron")

# 3) colormap
maxv = int(gdf["studios_count"].max()) if not gdf.empty else 1
colormap = linear.YlOrRd_09.scale(0, maxv)
colormap.caption = "Studios count"

# 4) choropleth + mouse info
folium.GeoJson(
    gdf,
    style_function=lambda feature: {
        "fillColor": colormap(feature["properties"].get("studios_count", 0)),
        "color": "gray",
        "weight": 1,
        "fillOpacity": 0.7,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["outcode", "studios_count", "organisations", "listings"],
        aliases=["Outcode", "Studios", "Organisations", "Listings"],
        localize=True,
    ),
    popup=folium.GeoJsonPopup(
        fields=["outcode", "studios_count", "organisations", "listings"],
        aliases=["Outcode", "Studios", "Organisations", "Listings"],
    ),
).add_to(m)

colormap.add_to(m)
folium.LayerControl().add_to(m)

out_html = "plymouth_studio_heatmap.html"
m.save(out_html)
print("Map saved to", out_html)
