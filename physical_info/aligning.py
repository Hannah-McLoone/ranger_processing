import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_bounds
import numpy as np
import pandas as pd
#______________getting data and formatting to same size_______________________

# Desired output parameters
x = np.array([8.23064,8.81675], dtype=np.float64)
y = np.array([4.94668,5.77684], dtype=np.float64)
resolution =  np.float64(0.001)
dst_crs = "EPSG:4326"
width = int(round(x[1] - x[0],6) / resolution) + 1
height =  int(round(y[1] - y[0],6) / resolution) + 1

bounds = (x[0], y[0], x[1], y[1])  # xmin, ymin, xmax, ymax



# Create the target transform from bounds and dimensions
dst_transform = from_bounds(*bounds, width=width, height=height)
dst_shape = (height, width)

def open_and_reproject_to_dimensions(file, dst_crs, dst_transform, dst_shape):
    with rasterio.open(file) as src:
        src_array = src.read(1)
        invalid = src_array[0][0]
        src_array = np.where(src_array == invalid, np.nan, src_array)
        
        reprojected_array = np.empty(dst_shape, dtype=src_array.dtype)
        
        reproject(
            source=src_array,
            destination=reprojected_array,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=dst_transform,
            dst_crs=dst_crs,
            resampling=Resampling.nearest
        )
        
    return reprojected_array

# Reproject both rasters to the same fixed dimensions
forest = open_and_reproject_to_dimensions("physical_info/forest_condition.tif", dst_crs, dst_transform, dst_shape)
population = open_and_reproject_to_dimensions("physical_info/population.tif", dst_crs, dst_transform, dst_shape)
elevation = open_and_reproject_to_dimensions("physical_info/elevation.tif", dst_crs, dst_transform, dst_shape)
water = open_and_reproject_to_dimensions("physical_info/water.tif", dst_crs, dst_transform, dst_shape)
water_seasonality = open_and_reproject_to_dimensions("physical_info/water_seasonality.tif", dst_crs, dst_transform, dst_shape)



rank = np.loadtxt("rank.csv", delimiter=",")
speed = np.loadtxt("speed.csv", delimiter=",")
#flipping to match
speed = speed[::-1]
rank = rank[::-1]



#_______________________prepare for machine learning_______________________


# Flatten inputs and target
X = np.stack([population.ravel(), elevation.ravel(), forest.ravel()], axis=1)  # shape (10000, 3)
y = speed.ravel()  # shape (10000,)
flat_speed = speed.ravel()

flat_f1 = population.ravel()
flat_f2 = elevation.ravel()
flat_f3 = forest.ravel()
flat_f4 = water.ravel()
flat_f5 = water_seasonality.ravel()

# Stack inputs
X = np.stack([flat_f1, flat_f2, flat_f3], axis=1)#include f4 and f5 ?????
y = flat_speed
y2 = rank.ravel()

# Mask to filter out any rows with NaNs in X or y
valid_mask = ~np.isnan(X).any(axis=1) & ~np.isnan(y)

# Apply mask
X_clean = X[valid_mask]
y_clean = y[valid_mask]
y2_clean = y2[valid_mask]

df = pd.DataFrame(X_clean, columns=['population', 'elevation', 'forest'])
df["speed"] = y_clean 
df["rank"] = y2_clean
df.to_csv('features_speed_and_rank.csv', index=False)

