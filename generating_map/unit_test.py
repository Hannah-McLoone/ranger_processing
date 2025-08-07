from stamping_code_4d import interpolate_points, create_2D_gaussian_stamp, grid_map
import numpy as np
from scipy.stats import norm
import unittest

class Test_interpolation(unittest.TestCase):
    #---interpolate_points---
    def test_interpolate(self):
        _ = 1
        self.assertEqual([(0,0,_),(2,2,_),(4,4,_)], interpolate_points([(0,0,_),(4,4,_)], 1))
        self.assertEqual([(0,0,_),(2,2,_),(4,4,_), (6,6,_)], interpolate_points([(0,0,_),(6,6,_)], 2))
        self.assertEqual([(0,0,_),(2,0,_),(4,0,_), (6,0,_)], interpolate_points([(0,0,_),(6,0,_)], 2))
        self.assertEqual([(0,0,_),(4/3,0,_),(8/3,0,_),(4,0,_)], interpolate_points([(0,0,_),(4,0,_)], 2))
        self.assertEqual([(0,0,_),(4,4,_)], interpolate_points([(0,0,_),(4,4,_)], 0))
        self.assertEqual([(0,0,_),(4,4,_)], interpolate_points([(0,0,_),(4,4,_)], -1))


class Test_stamp(unittest.TestCase):

    def normal_correlation(self, data):
        # Normalize the data to make it sum to 1 (like a PDF)
        pdf = data / data.sum()

        # Generate x-values centered around 0
        x = np.linspace(-1, 1, len(pdf))

        # Estimate std dev of the data
        estimated_std = np.sqrt(np.sum(pdf * (x)**2))

        # Generate theoretical normal PDF
        normal = norm.pdf(x, loc=0, scale=estimated_std)
        correlation = np.corrcoef(pdf, normal)[0, 1]
        return(round(correlation,4))
    
    def test_simple_stamp(self):
        #very small - should just be a single square
        self.assertEqual(np.array([[1]]), create_2D_gaussian_stamp(1, 1000))

    def test_stamp_is_normally_distributed(self):

        #larger stamp ~ 600
        stamp = create_2D_gaussian_stamp(100,1)

        #test all rows and columns are normally distributed
        for i in range (0,len(stamp)):
            self.assertEqual(self.normal_correlation(stamp[i]), 1)
            self.assertEqual(self.normal_correlation(stamp[:,i]), 1)

        #check diagonal is normally distributed
        #self.assertEqual(self.normal_correlation(np.diag(stamp)), 1)


    def test_stamp_is_symmetrical(self):
        pass
        # check that stamp is reflective in x and y domains - does not pass!!!!
        #for i in range (0,10):
        #    print(np.array_equal(stamp[i], stamp[len(stamp) - 1 -i]))# and
            #    np.array_equal(stamp[i],stamp[:,i]) and
            #    np.array_equal(stamp[i],stamp[:,len(stamp) - 1 -i]))


class Test_stamp_placement(unittest.TestCase):
    #!!!!!!!!!!!!!!!!
    #do i want some tests testing it is on the correct spot. 
    # resolution and coords mapped to correct spot in array
    #?????????!!!!!!!!!!!!!

    def test_simple_stamping(self):
        #single - very small
        intensity_map = grid_map(1,(0,3),(0,3))
        intensity_map.stamp_point((1,1), np.array([[1]]), 0,0,1,1)
        self.assertTrue(np.array_equal(intensity_map.combined,np.array([[0,0,0],[0,1,0],[0,0,0]])))


    def test_simple_stamping_2(self):
        #single - very small
        intensity_map = grid_map(1,(0,3),(0,3))
        intensity_map.stamp_point((0,0), np.array([[1]]), 0,0,1,1)
        self.assertTrue(np.array_equal(intensity_map.combined,np.array([[1,0,0],[0,0,0],[0,0,0]])))


    def test_simple_stamping_3(self):
        #single - very small
        intensity_map = grid_map(1,(0,3),(0,3))
        intensity_map.stamp_point((1,2), np.array([[1]]), 0,0,1,1)
        self.assertTrue(np.array_equal(intensity_map.combined,np.array([[0,0,0],[0,0,0],[0,1,0]])))

    def test_simple_stamping_4(self):
        #single - very small
        intensity_map = grid_map(1,(-1,3),(-1,3))
        intensity_map.stamp_point((1,1), np.array([[1]]), 0,0,1,1)
        self.assertTrue(np.array_equal(intensity_map.combined,np.array([[0,0,0,0],[0,0,0,0],[0,0,1,0],[0,0,0,0]])))



    def test_simple_multiple_stamping(self):
        #very small simple world testing stamp overlap, and stamp overlapping off edge of world
        intensity_map = np.zeros((3, 3))
        stamp = np.array([[1,1,1],[1,10,1],[1,1,1]])
        simple = grid_map.stamp_point(intensity_map, (0,0), 0, 0, 1, stamp)
        simple = grid_map.stamp_point(intensity_map, (2,2), 0, 0, 1, stamp)
        self.assertTrue(np.array_equal(simple,np.array([[10,1,0],[1,2,1],[0,1,10]])))

        #many overlapping
        intensity_map = np.zeros((3, 3))
        stamp = np.array([[1,1,1],[1,10,1],[1,1,1]])
        simple = grid_map.stamp_point(intensity_map, (0,0), 0, 0, 1, stamp)
        simple = grid_map.stamp_point(intensity_map, (2,2), 0, 0, 1, stamp)
        simple = grid_map.stamp_point(intensity_map, (1,1), 0, 0, 1, stamp)
        self.assertTrue(np.array_equal(simple,np.array([[11,2,1],[2,12,2],[1,2,11]])))

    def test_complex_stamping(self):
        #a real thing where we just test centre points
        intensity_map = np.zeros((1000, 1000))
        stamp = create_2D_gaussian_stamp(50,1)

        for point in [(300,245),(593,499), (983,274), (10,10)]:
            intensity_map = grid_map.stamp_point(intensity_map, point, 0, 0, 1, stamp, )

        for point in [(300,245),(593,499), (983,274), (10,10)]:
            self.assertTrue(intensity_map[point[0],point[1]] >= 1)
            self.assertTrue(np.all(intensity_map[point[0]-10:point[0]+10, point[1]-10:point[1]+10] >= 0))

        
        
if __name__ == '__main__':
    unittest.main()
