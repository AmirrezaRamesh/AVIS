#!/usr/bin/env python3
import sys
sys.path.append('/home/tensorcore/avis_iman/AVIS/src/avis/avis')

from avis.image_editing import imageEditing
from avis.lane_detector import laneDetector
from avis.path_generator import pathGenrator
import avis.global_vars as global_vars
# from avis.yegane import LaneDetector

import numpy as np

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32MultiArray
from cv_bridge import CvBridge
import cv2
import time

class LineNode(Node):
    def __init__(self):
        super().__init__('line_node')

        self.camera_sub = self.create_subscription(Image, '/camera', self.camera_callback, 10)
        self.line_pub = self.create_publisher(Float32MultiArray, '/line', 10)

        self.bridge = CvBridge()
        # self.lane_detector = LaneDetector()   

        self.get_logger().info('Line Node Started.')

    def camera_callback(self, msg):

        try:
            # if self.lane_detector.any_road:
            #     self.get_logger().info('No line Detected!')

            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            self.process_image(cv_image)
        except Exception as e:
            self.get_logger().error(f"Camera callback error: {e}")

    def publish_line(self, angle, offset, curve, state):

        msg = Float32MultiArray()
        msg.data = [float(angle), float(offset), float(curve), float(state)]
        self.line_pub.publish(msg)
        # self.get_logger().info(f'Published line: [angle={angle:.2f}, offset={offset:.2f}]')

    def process_image(self, image):
        t1 = time.time()
        print('AAAAAAAAAAAAAAAAA')
        cv2.imshow('ffff',image)

        try:

            # road, distance, degree, curve = self.lane_detector.process_frame(image)

            # cv2.imshow("Detected Lanes", road)
            # cv2.waitKey(1)

            flag = 0.0
            if image is not None:
                try:
                    #plt.imshow(img)
                    #plt.show()
                    global_vars.x_car_midline_point = 350
                    img_copy = image.copy()
                    flag = 1.0
                    image = cv2.blur(image,(5,5),3)
                    binarized_img = imageEditing.binarize_img(image)


                    bl,br = [126,549],[1280,549]
                    tl,tr = [423,356],[990,356]
                    pts1 = np.float32([bl,br,tl,tr])
                    pts2 = np.float32([[0,800],[600,800],[0,0],[600,0]])
                    transMat = cv2.getPerspectiveTransform(pts1,pts2)
                    pers = cv2.warpPerspective(binarized_img,transMat,(600,800))


                    global_vars.out = np.dstack((pers,pers,pers))
                    if global_vars.initialized_flag == False:
                        laneDetector.initialize_sliding_window(pers)
                    else:
                        laneDetector.sliding_window(pers)
                    
                    print(f'dist mid = {global_vars.distance_middle_line}\ndist left = {global_vars.distance_from_left_line}\ndist right = {global_vars.distance_from_right_line}')
                    print(f'curve radius = {global_vars.curve_radius}\ndegree = {global_vars.degree_middle_line}')
                    
                    cv2.imshow('BIV',global_vars.out)
                    #zzzz = visualizationClass.inverse_warp(global_vars.out,transMat,(img_copy.shape[1],img_copy.shape[0]))
                    #global_vars.out2 = cv2.addWeighted(img_copy,1,zzzz,1,0)
                    global_vars.out2 = img_copy
                    cv2.putText(global_vars.out2,f'dist={global_vars.distance_middle_line}',(50,50),fontFace=cv2.FONT_HERSHEY_SIMPLEX,fontScale=2,color=(0,0,0))
                    cv2.putText(global_vars.out2,f'degree={global_vars.degree_middle_line}',(50,100),fontFace=cv2.FONT_HERSHEY_SIMPLEX,fontScale=2,color=(0,0,0))
                    cv2.circle(global_vars.out2,(bl[0],bl[1]),4,(0,0,255),-1)
                    cv2.circle(global_vars.out2,(br[0],br[1]),4,(0,0,255),-1)
                    cv2.circle(global_vars.out2,(tl[0],tl[1]),4,(0,0,255),-1)
                    cv2.circle(global_vars.out2,(tr[0],tr[1]),4,(0,0,255),-1)

                    cv2.imshow('frame',global_vars.out2)
                    # cv2.imshow("frame", frame)
                    cv2.waitKey(1)

                    self.publish_line(global_vars.distance_middle_line, global_vars.degree_middle_line, global_vars.curve_radius)

                except Exception as e:
                            self.get_logger().error(f"Lane detection failed: {e}")
        except Exception as e:
            self.get_logger().error(f"Lane detection failed: {e}")

            msg = Float32MultiArray()
            msg.data = [0.0, 0.0,0.0]
            self.line_pub.publish(msg)
        f = 1/(time.time() - t1)
        # self.get_logger().info(f'Update frequency: {f:.2f} Hz')

def main(args=None):
    rclpy.init(args=args)
    node = LineNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
