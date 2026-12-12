'''
this code will make best paths for our car
'''

import numpy as np
import cv2 as cv

import global_vars

class pathGenrator():
    def __init__(self):
        pass

    @staticmethod
    def poly_fit(x,y,src):
        poly_fit = np.polyfit(y,x,2)
        ploty = np.linspace(0,src.shape[0]-1,src.shape[0])
        plotx = poly_fit[0]*ploty**2 + poly_fit[1]*ploty + poly_fit[2]
        return plotx,ploty,poly_fit
    
    @staticmethod
    def drawPolyLine(x,y,color = (255,0,0)):
        pts = np.column_stack((x, y))            # shape (N, 2), floats
        pts = np.round(pts).astype(np.int32)             # round THEN cast
        pts = pts.reshape((-1, 1, 2))  
        cv.polylines(global_vars.out, [pts], isClosed=False, color=color,thickness=5)
        return global_vars.out
    
    @staticmethod
    def midline_generator():
        global_vars.midpoint_equation = (global_vars.left_equation+global_vars.right_equation)/2
        y_middle_points = np.linspace(0,global_vars.out.shape[0]-1,global_vars.out.shape[0])
        x_middle_points = global_vars.midpoint_equation[0]*(y_middle_points**2) + global_vars.midpoint_equation[1] * y_middle_points
        x_middle_points += global_vars.midpoint_equation[2]
        pathGenrator.drawPolyLine(x_middle_points,y_middle_points,(0,255,0))

    @staticmethod
    def cars_midline():
        x_car_line = global_vars.x_car_midline_point
        cv.line(global_vars.out,(x_car_line,0),(x_car_line,global_vars.out.shape[0]),(0,255,255),3)
        return global_vars.out
        