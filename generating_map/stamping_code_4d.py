import numpy as np
def interpolate_points(points, num_extra_points):
    #Linearly interpolates between a list of (x, y,z) points.
    #should this be influenced by speed???
    #num_extra_points is number of extra points per pairing
    
    if num_extra_points < 1:
        return points

    interpolated = []
    for i in range(len(points) - 1):
        x0, y0, z0 = points[i]
        x1, y1, z1 = points[i + 1]
        interpolated.append((x0, y0,z0))  # Add the starting point

        for j in range(1, num_extra_points + 1):
            t = j / (num_extra_points + 1)
            x = x0 + t * (x1 - x0)
            y = y0 + t * (y1 - y0)
            z = z0 + t * (z1 - z0)
            interpolated.append((x, y, z))

    interpolated.append(points[-1])  # Add the final point
    return interpolated


def create_2D_gaussian_stamp(true_sigma, resolution):
    # the stamp has a sigma which is 1/3 that of the (half) width of the stamp
    # it is a set parameter which means 99.7 percent of noise is captured within stamp.
    unit_sigma = 1/3

    # the size of the stamp is chosen to scale the relative sigma to be desired value
    # assumption that it is odd number to get 'centre' square
    stamp_full_width = 2 * int((true_sigma / resolution) / unit_sigma) + 1

    x_stamp = np.linspace(-1,1, stamp_full_width, endpoint=True)
    y_stamp = np.linspace(-1,1, stamp_full_width, endpoint=True)
    X, Y = np.meshgrid(x_stamp, y_stamp)
    dist_sq = X ** 2 + Y ** 2
    gaussian_2d = (1 / (2 * np.pi * unit_sigma ** 2)) * np.exp(-dist_sq / (2 * unit_sigma ** 2))
    gaussian_2d = gaussian_2d / np.max(gaussian_2d) # if we want to be scaled so centre point = 1
    return apply_circular_mask(gaussian_2d)#is this very dumb???!!???!




def apply_circular_mask(arr):
    h, w = arr.shape
    assert h == w, "Array must be square"
    r = h // 2  # radius
    y, x = np.ogrid[:h, :w]
    center = (h // 2, w // 2)
    mask = (x - center[1])**2 + (y - center[0])**2 <= r**2
    arr[~mask] = 0
    return arr


class grid_map:
    def __init__(self, resolution, x_range, y_range):
        self.resolution = resolution
        self.x_range = x_range
        self.y_range = y_range
        self.directional = False # this is just to speed up testing


        self.width = int(round(x_range[1] - x_range[0],6) / resolution) + 1
        self.height = int(round(y_range[1] - y_range[0],6) / resolution) + 1 #???????

        self.combined = np.zeros((self.height, self.width))
        self.north = np.zeros((self.height, self.width))
        self.south = np.zeros((self.height, self.width))
        self.east = np.zeros((self.height, self.width))
        self.west = np.zeros((self.height, self.width))

    def stamp_point(self, data_point, stamp, n,s,e,w):
        #data point is (x,y) !!!!
        stamp_full_width = np.shape(stamp)[0]

        # Compute top-left corner of where to place the stamp
        # assumes the stamp has the odd width
        start_y = int((data_point[1] - self.y_range[0])//self.resolution - (stamp_full_width -1) // 2)
        start_x = int((data_point[0] - self.x_range[0])//self.resolution - (stamp_full_width-1) // 2)

        #--------------------
        #this section is just to Handle partial overlap. 
        #can be simplified if we know all points lie well within grid. 
        # written by chatgpt
        map_y1 = max(start_y, 0)
        map_y2 = min(start_y + stamp_full_width, self.height)
        map_x1 = max(start_x, 0)
        map_x2 = min(start_x + stamp_full_width, self.width)

        stamp_y1 = max(0, -start_y)
        stamp_y2 = stamp_y1 + (map_y2 - map_y1)
        stamp_x1 = max(0, -start_x)
        stamp_x2 = stamp_x1 + (map_x2 - map_x1)

        if map_y1 < map_y2 and map_x1 < map_x2:
            self.combined[map_y1:map_y2, map_x1:map_x2] += stamp[stamp_y1:stamp_y2, stamp_x1:stamp_x2]
            if self.directional == True:
                self.north[map_y1:map_y2, map_x1:map_x2] += stamp[stamp_y1:stamp_y2, stamp_x1:stamp_x2] * n
                self.south[map_y1:map_y2, map_x1:map_x2] += stamp[stamp_y1:stamp_y2, stamp_x1:stamp_x2] * s
                self.east[map_y1:map_y2, map_x1:map_x2] += stamp[stamp_y1:stamp_y2, stamp_x1:stamp_x2] * e
                self.west[map_y1:map_y2, map_x1:map_x2] += stamp[stamp_y1:stamp_y2, stamp_x1:stamp_x2] * w


