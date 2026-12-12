'''
this code will detect will detect lines and pass the white or yellow points to path generator
'''

import numpy as np
import cv2 as cv
import sys
sys.path.append('/home/tensorcore/avis_iman/AVIS/src/avis/avis')
# import matplotlib
# matplotlib.use('TkAgg')
# import matplotlib.pyplot as plt
# from path_generator import pathGenrator
import global_vars 
from measures import measureClass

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

class laneDetector():
    def __init__(self):
        pass

    @staticmethod
    def check_line_prob(left_lane_inds,right_lane_inds):
        threshold = 8000
        left_prob,right_prob = True,True
        print(len(right_lane_inds))
        if (len(left_lane_inds) < threshold):left_prob = False
        if (len(right_lane_inds) < threshold):right_prob = False
        return left_prob,right_prob
        
    
    @staticmethod
    def initialize_sliding_window(src):
        nwindow = 9
        midpoint = int(src.shape[1]//2)
        cropped = src[int(2*src.shape[0]//4):,:]

        histogram = np.sum(cropped,axis=0)
        histogram = np.uint8((histogram*255)/np.max(histogram))

        left_x_current = np.argmax(histogram[:midpoint])
        right_x_current = np.argmax(histogram[midpoint:])+midpoint
        margin = 80

        left_lane_inds = np.array([],dtype='uint16')
        right_lane_inds = np.array([],dtype='uint16')

        
        nonzero = src.nonzero()
        nonzerox = nonzero[1]
        nonzeroy = nonzero[0]
        cropped = src[:src.shape[0]//nwindow,:]

        point = 0
        for _ in range(nwindow):
            l_left_x = left_x_current - margin
            r_left_x = left_x_current + margin
            l_right_x = right_x_current - margin
            r_right_x = right_x_current + margin

            #cv.rectangle(out,(l_right_x,point),(r_right_x,point + cropped.shape[0]),(0,255,0),2)

            good_left_lane_inds = []
            good_left_lane_inds = ((nonzerox >= l_left_x)&(nonzerox <= r_left_x)&(nonzeroy >= point)&
                                   (nonzeroy <= point + src.shape[0]//nwindow)).nonzero()[0]
            good_right_lane_inds = []
            good_right_lane_inds = ((nonzerox >= l_right_x)&(nonzerox <= r_right_x)&(nonzeroy >= point)&
                                   (nonzeroy <= point + src.shape[0]//nwindow)).nonzero()[0]
            
            point = point + cropped.shape[0]

            left_lane_inds = np.append(left_lane_inds,good_left_lane_inds)
            right_lane_inds = np.append(right_lane_inds,good_right_lane_inds)
            if (len(good_left_lane_inds) > 40):
                left_x_current = int(np.mean(nonzerox[good_left_lane_inds]))
            if (len(good_right_lane_inds) > 40):
                right_x_current = int(np.mean(nonzerox[good_right_lane_inds]))

        leftx = nonzerox[left_lane_inds]
        rightx = nonzerox[right_lane_inds]
        lefty = nonzeroy[left_lane_inds]
        righty = nonzeroy[right_lane_inds]

        plotx_left,ploty_left,global_vars.left_equation = pathGenrator.poly_fit(leftx,lefty,src)
        global_vars.out = pathGenrator.drawPolyLine(plotx_left,ploty_left) 
        plotx_right,ploty_right,global_vars.right_equation = pathGenrator.poly_fit(rightx,righty,src)
        global_vars.out = pathGenrator.drawPolyLine(plotx_right,ploty_right,(0,0,255))
        pathGenrator.midline_generator()

        
        global_vars.out = pathGenrator.cars_midline()
        measureClass.distance_from_midline()
        measureClass.distance_from_leftline()
        measureClass.distance_from_rightline()
        measureClass.degree_from_midline()
        measureClass.radius_curve()

        global_vars.initialized_flag = True
    
    @staticmethod
    def sliding_window(src):
        margin = 90
        nonzero = src.nonzero()
        nonzerox = nonzero[1]
        nonzeroy= nonzero[0]

        left_equation = global_vars.left_equation
        right_equation = global_vars.right_equation

        left_lane_inds = ((nonzerox <= src.shape[1]//2-10)&
                          (nonzerox <= left_equation[0]*(nonzeroy**2) + left_equation[1]*(nonzeroy) + left_equation[2] + margin)&
                          (nonzerox >= left_equation[0]*(nonzeroy**2) + left_equation[1]*(nonzeroy) + left_equation[2] - margin)).nonzero()[0]
        right_lane_inds = ((nonzerox >= src.shape[1]//2 + 10)&
                          (nonzerox <= right_equation[0]*(nonzeroy**2) + right_equation[1]*(nonzeroy) + right_equation[2] + margin)&
                          (nonzerox >= right_equation[0]*(nonzeroy**2) + right_equation[1]*(nonzeroy) + right_equation[2] - margin)).nonzero()[0]
        
        prob_left_line,prob_right_line = laneDetector.check_line_prob(left_lane_inds,right_lane_inds)

        if(prob_right_line == True and prob_left_line == True): #we have both lines
            leftx = nonzerox[left_lane_inds]
            rightx = nonzerox[right_lane_inds]
            lefty = nonzeroy[left_lane_inds]
            righty = nonzeroy[right_lane_inds]


            plotx_left,ploty_left,global_vars.left_equation = pathGenrator.poly_fit(leftx,lefty,src)
            global_vars.out = pathGenrator.drawPolyLine(plotx_left,ploty_left) 
            plotx_right,ploty_right,global_vars.right_equation = pathGenrator.poly_fit(rightx,righty,src)
            global_vars.out = pathGenrator.drawPolyLine(plotx_right,ploty_right,(0,0,255))
            pathGenrator.midline_generator()

            
            measureClass.distance_from_midline()
            measureClass.distance_from_leftline()
            measureClass.distance_from_rightline()
            '''
            if laneDetector.car_midline_handler() == True:
                measureClass.distance_from_leftline()
                measureClass.distance_from_rightline()'''
            global_vars.out = pathGenrator.cars_midline()
            measureClass.degree_from_midline()
            measureClass.radius_curve()
            measureClass.distance_optimom_midline_left()
            measureClass.distance_optimom_midline_right()
        elif(prob_left_line == False and prob_right_line == False):
            global_vars.initialized_flag = False
        else:
            laneDetector.missing_one_line_detecttion(prob_left_line,prob_right_line,left_lane_inds,right_lane_inds,nonzerox,nonzeroy)

    @staticmethod
    def missing_one_line_detecttion(prob_left , prob_right,left_lane_inds,right_lane_inds,nonzerox,nonzeroy):
        global_vars.x_car_midline_point = 350
        if (prob_left == False):
            rightx = nonzerox[right_lane_inds]
            righty = nonzeroy[right_lane_inds]

            plotx_right,ploty_right,global_vars.right_equation = pathGenrator.poly_fit(rightx,righty,global_vars.out)
            global_vars.out = pathGenrator.drawPolyLine(plotx_right,ploty_right,(0,0,255))

            global_vars.midpoint_equation[0] = global_vars.right_equation[0]
            global_vars.midpoint_equation[1] = global_vars.right_equation[1]
            global_vars.midpoint_equation[2] = global_vars.right_equation[2]-global_vars.distance_from_right_line
            y_middle_points = np.linspace(0,global_vars.out.shape[0]-1,global_vars.out.shape[0])
            x_middle_points = global_vars.midpoint_equation[0]*(y_middle_points**2) + global_vars.midpoint_equation[1] * y_middle_points
            x_middle_points += global_vars.midpoint_equation[2]
            pathGenrator.drawPolyLine(x_middle_points,y_middle_points,(0,255,0))

            #global_vars.out = pathGenrator.cars_midline()
            measureClass.distance_from_midline()
            global_vars.distance_from_left_line = None
            measureClass.distance_from_rightline()
            '''
            if laneDetector.car_midline_handler() == True:
                measureClass.distance_from_leftline()
                measureClass.distance_from_rightline()'''
            global_vars.out = pathGenrator.cars_midline()
            measureClass.degree_from_midline()
            measureClass.radius_curve()
        else :
            leftx = nonzerox[left_lane_inds]
            lefty = nonzeroy[left_lane_inds]

            plotx_left,ploty_left,global_vars.left_equation = pathGenrator.poly_fit(leftx,lefty,global_vars.out)
            global_vars.out = pathGenrator.drawPolyLine(plotx_left,ploty_left)

            global_vars.midpoint_equation[0] = global_vars.left_equation[0]
            global_vars.midpoint_equation[1] = global_vars.left_equation[1]
            global_vars.midpoint_equation[2] = global_vars.left_equation[2]+global_vars.distance_optimum_from_leftline
            y_middle_points = np.linspace(0,global_vars.out.shape[0]-1,global_vars.out.shape[0])
            x_middle_points = global_vars.midpoint_equation[0]*(y_middle_points**2) + global_vars.midpoint_equation[1] * y_middle_points
            x_middle_points += global_vars.midpoint_equation[2]
            pathGenrator.drawPolyLine(x_middle_points,y_middle_points,(0,255,0))

            #global_vars.out = pathGenrator.cars_midline()
            measureClass.distance_from_midline()
            global_vars.distance_from_right_line = None
            measureClass.distance_from_leftline()
            '''
            if laneDetector.car_midline_handler() == True:
                measureClass.distance_from_leftline()
                measureClass.distance_from_rightline()'''
            global_vars.out = pathGenrator.cars_midline()
            measureClass.degree_from_midline()
            measureClass.radius_curve()
    
    @staticmethod
    def car_midline_handler():
        threshold = 140
        if global_vars.distance_from_left_line <= threshold:
            global_vars.x_car_midline_point = 250
            return True
        if global_vars.distance_from_right_line <= threshold:
            global_vars.x_car_midline_point = 450
            return True
        return False    
        
    
    @staticmethod
    def initialize_one_line_slidingwindow(mode):
        pass

    

    
