import xml.etree.ElementTree as ET
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt



def format_gpx(gpx_file):
    tree = ET.parse(gpx_file)
    root = tree.getroot()

    ns = {'default': 'http://www.topografix.com/GPX/1/1'}

    points = []

    for track_index, trk in enumerate(root.findall('default:trk', ns)):
        track_name_elem = trk.find('default:name', ns)
        track_name = track_name_elem.text if track_name_elem is not None else f"Track_{track_index + 1}"

        for segment_index, seg in enumerate(trk.findall('default:trkseg', ns)):
            for trkpt in seg.findall('default:trkpt', ns):
                lat = float(trkpt.attrib['lat'])
                lon = float(trkpt.attrib['lon'])
                time_elem = trkpt.find('default:time', ns)
                time = time_elem.text if time_elem is not None else None

                points.append({
                    'track': track_name,
                    'segment': segment_index + 1,
                    'x': lon,
                    'y': lat,
                    'time': time
                })

    df = pd.DataFrame(points)
    df['time'] = pd.to_datetime(df['time'])
    return df





def haversine(lon1, lat1, lon2, lat2):
    #(x,y) (lon, lat)
    R = 6371000  # Earth radius in meters
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * c


def directional_distance(row):
    lat1, lon1, lat2, lon2 = row['prev_y'], row['prev_x'], row['y'], row['x']

    if pd.isnull(lat1) or row['track'] != row['prev_track'] or row['segment'] != row['prev_segment']:
        return pd.Series([np.nan, np.nan, np.nan, np.nan, np.nan])
    
    # Latitude and longitude differences
    lat_diff = lat2 - lat1
    lon_diff = lon2 - lon1


    # Compute individual directional distances
    #because i like the x,y convention
    #(x,y) (lon, lat)
    distance = haversine(lon1,lat1, lon2,lat2)

    dist_north = haversine(lon1,lat1, lon1,lat2) if lat_diff > 0 else 0
    dist_south = haversine(lon1,lat1, lon1,lat2) if lat_diff < 0 else 0
    dist_east  = haversine(lon1,lat1, lon2,lat1) if lon_diff > 0 else 0
    dist_west  = haversine(lon1,lat1, lon2,lat1) if lon_diff < 0 else 0

    # Total distance to normalize
    total = dist_north**2 + dist_south**2 + dist_east**2 + dist_west**2

    # Avoid division by zero
    if total == 0:
        return pd.Series([0,0,0,0,0])

    # Relative distances - unit vector components
    rel_north = dist_north / sqrt(total)
    rel_south = dist_south / sqrt(total)
    rel_east  = dist_east / sqrt(total)
    rel_west  = dist_west / sqrt(total)

    # Format as strings with direction
    return pd.Series([distance, rel_north,rel_south,rel_east,rel_west])

    #return pd.Series([dist_north, dist_south, dist_east, dist_west])




def convert_to_speeds(df):
    #_______________________________________________________________________

    # Shift coordinates and time to compute differences
    df['prev_x'] = df['x'].shift()
    df['prev_y'] = df['y'].shift()
    df['prev_time'] = df['time'].shift()
    df['prev_track'] = df['track'].shift()
    df['prev_segment'] = df['segment'].shift()

    # Compute distance in meters
    df[['distance_m','north', 'south', 'east', 'west']]  = df.apply(
        lambda row: directional_distance(row),
        axis=1
    )


    #instead 4 columns, n,s,e,w

    # Compute time difference in seconds
    df['time_diff_s'] = (df['time'] - df['prev_time']).dt.total_seconds()

    # Compute speed (meters per second)
    df['speed_mps'] = df['distance_m'] / df['time_diff_s']
    df['speed_kmph'] = df['speed_mps'] * 3.6

    #drop intermediate columns
    df.drop(columns=['prev_track','track','segment','prev_segment','prev_x', 'prev_y', 'prev_time', 'speed_mps'], inplace=True) # distance_m, time_diff_s
    return df # with n s e w columns



"""

import pandas as pd
from datetime import datetime

data = {
    'x': [10, 10, 0, 40],
    'y': [5, 15, 0, 35],
    'time': [
        datetime(2025, 8, 1, 10, 0),
        datetime(2025, 8, 1, 11, 0),
        datetime(2025, 8, 1, 12, 0),
        datetime(2025, 8, 1, 13, 0)
    ],
    'track':[1,1,1,1],
    'segment':[1,1,1,1]
}

# Create the DataFrame
df = pd.DataFrame(data)
#cutting = df.loc[1234:1238].copy()
print(convert_to_speeds(df)[['north','south','east','west']])


import matplotlib.pyplot as plt

plt.plot(df["x"], df["y"], marker="o")
plt.show()


"""