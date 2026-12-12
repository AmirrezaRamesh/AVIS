'''
This code will ony edit on frames
forexample resize image , edge detection , saturation and etc.....
'''

import cv2 as cv
import numpy as np
# import matplotlib
# matplotlib.use('TkAgg')
# import matplotlib.pyplot as plt

class imageEditing():
    def __init__(self):
        pass

    @staticmethod
    def binarize_img(src):
        
        gray = cv.cvtColor(src,cv.COLOR_BGR2GRAY)
        edges = imageEditing.edge_detection(gray)
        saturation = imageEditing.saturation_detection(src)
        lines = np.zeros_like(edges)
        lines [(edges == 255) | (saturation == 255)] = 255
        return lines
        
    
    @staticmethod
    def edge_detection(src,mode = 'sobel_combine'):
        if mode == 'sobel_combine':
            sobely = cv.Sobel(src,cv.CV_64F,0,1)
            sobelx = cv.Sobel(src,cv.CV_64F,1,0)
            sobelx = np.uint16((sobelx*255)/np.max(sobelx))
            sobely = np.uint16((sobely*255)/np.max(sobely))
            mag_sobel = imageEditing.sobel_magnitude(sobelx,sobely)
            dir_sobel = imageEditing.sobel_direction(sobelx,sobely)
            edges = np.zeros_like(mag_sobel)
            edges[(mag_sobel == 1) & (dir_sobel == 1)] = 255
            #cv.imshow('aa',mag_sobel)
        return edges

    @staticmethod
    def sobel_magnitude(sobelx,sobely,threshold=(50,255)):
        magnitude = np.sqrt((sobelx**2+sobely**2))
        result = np.zeros_like(magnitude)
        result[(magnitude >= threshold[0]) & (magnitude <= threshold[1])] = 1
        return result

    @staticmethod
    def sobel_direction(sobelx,sobely,threshold=(0.3,1.7)):
        sobelx,sobely = np.abs(sobelx),np.abs(sobely)
        direction = np.arctan2(sobely,sobelx)
        result = np.zeros_like(direction)
        result[(direction >= threshold[0]) & (direction <= threshold[1])] = 1
        return result
    
    @staticmethod
    def saturation_detection(src,threshold = (100,255)):
        hls = cv.cvtColor(src,cv.COLOR_BGR2HLS)
        s_channel = hls[:,:,2]
        result = np.zeros_like(s_channel)
        result[(s_channel >= threshold[0]) & (s_channel <= threshold [1])] = 255
        return result
