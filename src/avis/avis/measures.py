import global_vars
import numpy as np


class measureClass:
    def __init__(self):
        pass
    
    @staticmethod
    def distance_two_equations(first_equation,second_equation,point):
        x1 = first_equation[0]*(point**2) + first_equation[1]*point + first_equation[2]
        x2 = second_equation[0]*(point**2) + second_equation[1]*point + second_equation[2]
        return np.float64(x2-x1)
    
    @staticmethod
    def distance_from_midline():
        global_vars.distance_middle_line = measureClass.distance_two_equations([0,0,global_vars.x_car_midline_point],global_vars.midpoint_equation,global_vars.point)
    
    @staticmethod
    def distance_from_leftline():
        global_vars.distance_from_left_line = np.abs(measureClass.distance_two_equations([0,0,global_vars.x_car_midline_point],global_vars.left_equation,global_vars.point))
    
    @staticmethod
    def distance_from_rightline():
        global_vars.distance_from_right_line = np.abs(measureClass.distance_two_equations([0,0,global_vars.x_car_midline_point],global_vars.right_equation,global_vars.point))
    
    @staticmethod
    def degree_from_midline():
        global_vars.degree_middle_line = np.arctan(2*global_vars.midpoint_equation[0]*global_vars.point+global_vars.midpoint_equation[1])
    
    @staticmethod
    def radius_curve():
        mid_equation = global_vars.midpoint_equation
        global_vars.curve_radius = (((1+(2*mid_equation[0]*global_vars.point+mid_equation[1])**2)**(1.5))/(np.abs(2*mid_equation[0])))
    
    @staticmethod 
    def distance_optimom_midline_left():
        mid_equation = global_vars.midpoint_equation
        global_vars.distance_optimum_from_leftline = np.abs(measureClass.distance_two_equations(mid_equation,global_vars.left_equation,global_vars.point))

    @staticmethod 
    def distance_optimom_midline_right():
        mid_equation = global_vars.midpoint_equation
        global_vars.distance_optimum_from_rightline = np.abs(measureClass.distance_two_equations(mid_equation,global_vars.right_equation,global_vars.point))