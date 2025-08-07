import matplotlib.pyplot as plt
import numpy as np

from formatting_speed_df import format_gpx, convert_to_speeds
df = format_gpx('All_patrol_tracks_000041_gpx.gpx')


# number of segments
unique_pairs = df[['track', 'segment']].drop_duplicates().to_numpy()
counts = []
for n in range (1,12):
    unique_pairs = df[['track', 'segment']].drop_duplicates().to_numpy()
    counts.append((unique_pairs[:, 1] == n).sum())


df = convert_to_speeds(df)


#histogram plot
fig, axes = plt.subplots(1, 3, figsize=(15, 4))

# Plot histograms
df['distance_m'] = np.minimum(df['distance_m'], 2000)
axes[0].hist(df['distance_m'], bins=100, color='skyblue', edgecolor='black')
axes[0].set_xlabel('Distance in metres')
axes[0].set_ylabel('Frequency')
axes[0].set_yticklabels([])


df['time_diff_s'] = np.minimum(df['time_diff_s'], 6000)
df['time_diff_s'] = np.maximum(df['time_diff_s'], -100)
df['time_diff_s'] = df['time_diff_s'] / 60
axes[1].hist(df['time_diff_s'], bins=100, color='salmon', edgecolor='black')
axes[1].set_xlabel('Time in minutes')
axes[1].set_ylabel('Frequency')
axes[1].set_yticklabels([])

df['speed_kmph'] = np.minimum(df['speed_kmph'], 50)
axes[2].hist(df['speed_kmph'], bins=100, color='lightgreen', edgecolor='black')
axes[2].set_xlabel('Speed in km per hour')
axes[2].set_ylabel('Frequency')
axes[2].set_yticklabels([])

# Adjust layout
plt.tight_layout()
plt.show()

















"""
# x y inclusive
x = [-5,20]
y = [2,8]
intensity_map = grid_map(1,x,y)

points = [(0,2), (1,4), (20,5)]
for p in points:
    intensity_map.stamp_point(p, np.ones((3,3)), 0,0,1,1)

intensity_map.stamp_point((12,4),np.array([[1]]), 0,0,1,1)


data = intensity_map.combined
ranks = rankdata(-data, method='average').reshape(data.shape)

height, width = data.shape

# Assume x and y define the edges of the image, not centers
x_start, x_end = x[0], x[1] +1
y_start, y_end = y[0], y[1] +1

plt.imshow(data, cmap='hot', extent=[x_start, x_end, y_start, y_end], origin='lower')

# Set ticks at pixel edges
x_edges = np.linspace(x_start, x_end, width + 1)
y_edges = np.linspace(y_start, y_end, height + 1)
plt.xticks(x_edges)
plt.yticks(y_edges)

# Turn on grid
plt.grid(True, color='white', linewidth=0.5)

plt.show()

"""