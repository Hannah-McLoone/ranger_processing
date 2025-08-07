import geopandas as gpd
import matplotlib.pyplot as plt


"""
not going to use these. not sure i trust how they look

"""



# Load the shapefile
shapefile_path = r'forest_condition\vectorized_forest_condition_CRNP(Oban_Division).shp'
#shapefile_path = r'elevation\vectorized_slope_elevation_CRNP(Oban_Division).shp'
#shapefile_path = r'population\vectorized_nga_pd_2000_1km_CRNP(Oban_Division).shp'




#turn shapefile into 2d array
gdf = gpd.read_file(shapefile_path)

print(gdf['geometry'])
# Basic summary of the data
#geometry is Polygon
#raster_value is number

# Plot using raster value to color
fig, ax = plt.subplots(figsize=(10, 8))
gdf.plot(column='raster_val', cmap='viridis', legend=True, ax=ax, edgecolor='black')

# Optional: Customize
ax.set_title("Polygons Colored by Raster Value")
#ax.set_axis_off()

plt.show()
