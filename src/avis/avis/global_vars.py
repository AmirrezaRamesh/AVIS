import numpy as np

out = None
out2 = None

distance_from_left_line = None #ROS
distance_from_right_line = None #ROS
midpoint_equation = np.array([])
left_equation = np.array([])
right_equation = np.array([])
point = 250
x_car_midline_point = 350
distance_middle_line = None #ROS
degree_middle_line = None #ROS
lane_width = None
initialized_flag = False
curve_radius = None #ROS
distance_optimum_from_leftline = None
distance_optimum_from_rightline = None