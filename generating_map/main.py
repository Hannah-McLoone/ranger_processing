from stamping_code_4d import *
import numpy as np
import matplotlib.pyplot as plt
from formatting_speed_df import format_gpx, convert_to_speeds
from scipy.stats import rankdata
import csv


"""
PARAMETERS:
- resolution
- sigma
- grid bounds
- density of intermediate points. 
"""
#using np because floating point errors causes an issue
#x, y inclusive
x = np.array([8.23064,8.81675], dtype=np.float64)
y = np.array([4.94668,5.77684], dtype=np.float64)


resolution = np.float64(0.001) 
true_sigma = 0.003 #0.0001 # 10 ish metres
point_density = 2





intensity_map = grid_map(resolution,x,y)
speed_map = grid_map(resolution,x,y)
stamp = create_2D_gaussian_stamp(true_sigma, resolution)

df = format_gpx('generating_map/All_patrol_tracks_000041_gpx.gpx')#!!!!!!!!!!!!!!!!
df = convert_to_speeds(df)


for idx, row in df.iterrows():
    if row['speed_kmph'] < 10 and row['speed_kmph']> 0:
        n = row['north']
        s = row['south']
        e = row['east']
        w = row['west']
        intensity_map.stamp_point((row['x'],row['y']), stamp, n,s,e,w)
        speed_map.stamp_point((row['x'],row['y']), stamp * row['speed_kmph'], n,s,e,w)



#_____________dividing speed by intensity to get average________________________


map_types = [(speed_map.north, intensity_map.north), 
             (speed_map.south, intensity_map.south),
             (speed_map.east, intensity_map.east),
             (speed_map.west, intensity_map.west),
             (speed_map.combined, intensity_map.combined)]


#got to do this for all of them
speed_map.combined = np.divide(speed_map.combined, intensity_map.combined, out=np.full_like(speed_map.combined, np.nan, dtype=np.float64), where=intensity_map.combined != 0)
#out= np.zeros_like(speed_map.north)


#_____________________ranking__________________________________________
shape = (intensity_map.height, intensity_map.width)
size = intensity_map.width * intensity_map.height
north_ranked = rankdata(intensity_map.north, method='max').reshape(shape) / size
south_ranked = rankdata(intensity_map.south, method='max').reshape(shape) / size
east_ranked = rankdata(intensity_map.east, method='max').reshape(shape) / size
west_ranked = rankdata(intensity_map.west, method='max').reshape(shape) / size
combined_ranked = rankdata(intensity_map.combined, method='max').reshape(shape) / size






np.savetxt("rank.csv", combined_ranked, delimiter=",", fmt="%.6f")
np.savetxt("speed.csv", speed_map.combined, delimiter=",", fmt="%.6f")


plt.imshow(speed_map.combined, cmap='hot', extent=[x[0],x[1],y[0],y[1]], origin='lower')
# + resolution to upper end of extent?

plt.colorbar()
plt.show()

#__________writing and displaying____________________

"""
arrays = [north_ranked, intensity_map.north, speed_map.north,
          south_ranked, intensity_map.south, speed_map.south,
          east_ranked, intensity_map.east, speed_map.east,
          west_ranked, intensity_map.west, speed_map.west,
          combined_ranked, intensity_map.combined, speed_map.combined]

names = [
    "north_ranked", "north_intensity", "north_speed",
    "south_ranked", "south_intensity", "south_speed",
    "east_ranked", "east_intensity", "east_speed",
    "west_ranked", "west_intensity", "west_speed",
    "combined_ranked", "combined_intensity", "combined_speed"
]

# Create a dictionary of name -> flattened array


flattened_arrays = {name: arr.flatten(order='C') for name, arr in zip(names, arrays)}

# Stack the arrays column-wise
data = np.stack(list(flattened_arrays.values()), axis=1)

# Write to CSV
with open('map_comparison.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(flattened_arrays.keys())  # Column headers
    writer.writerows(data)


plt.imshow(combined_ranked, cmap='hot', extent=[x[0],x[1],y[0],y[1]], origin='lower')
# + resolution to upper end of extent?

plt.colorbar()
plt.show()



"""

"""
in the 2d arrays: [[..],[..]..]
[[y=0],[y=1],...]
[x=0,x=1,...]

so first element of first aray is the lowest value for both
this means it goes bottom left in visual display 
(first item in list is bottom row)
origin='lower' for heatmap

"""