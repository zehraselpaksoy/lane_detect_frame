import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np

class SmartBlackLaneFollower(Node):
    def __init__(self):
        super().__init__('smart_black_lane_follower')
        self.bridge = CvBridge()
        self.subscriber = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.twist = Twist()

        self.last_turn_direction = 0.0  # Son yön (pozitif: sola, negatif: sağa)
        self.searching = False
        self.search_attempts = 0
        self.max_search_attempts = 20  # 20 kez döner, hâlâ bulamazsa durur

        self.get_logger().info("🧠 Akıllı siyah şerit takipçisi başlatıldı.")

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # Siyah maskeleme
        lower_black = np.array([0, 0, 0])
        upper_black = np.array([30, 30, 30])
        mask = cv2.inRange(frame, lower_black, upper_black)

        h, w = mask.shape
        search_top = int(3 * h / 4)
        search_bot = int(3 * h / 4 + 20)
        mask[0:search_top, :] = 0
        mask[search_bot:h, :] = 0

        M = cv2.moments(mask)

        if M['m00'] > 0:
            # Şerit bulundu
            cx = int(M['m10'] / M['m00'])
            cy = int(M['m01'] / M['m00'])
            error = cx - w // 2

            self.twist.linear.x = 0.4
            self.twist.angular.z = -float(error) / 80.0

            self.last_turn_direction = self.twist.angular.z
            self.searching = False
            self.search_attempts = 0
        else:
            # Şerit bulunamadı → Son yöne göre dönüş başlat
            self.searching = True
            self.search_attempts += 1

            self.twist.linear.x = 0.0
            if self.search_attempts < self.max_search_attempts:
                self.twist.angular.z = 0.3 if self.last_turn_direction >= 0 else -0.3
            else:
                self.twist.angular.z = 0.0  # Artık tamamen dur

        self.publisher.publish(self.twist)

        # Görsel gösterim
        if M['m00'] > 0:
            cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)
        cv2.imshow("Mask", mask)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = SmartBlackLaneFollower()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
