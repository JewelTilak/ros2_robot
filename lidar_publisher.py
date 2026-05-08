import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
import math
import random

class LidarPublisher(Node):
    def __init__(self):
        super().__init__('lidar_publisher')

        # Publisher for laser scan
        self.scan_pub = self.create_publisher(LaserScan, '/scan', 10)
        self.tf_broadcaster = TransformBroadcaster(self)

        # Timer runs every 0.1 seconds
        self.timer = self.create_timer(0.1, self.publish_scan)
        self.get_logger().info('LIDAR is running!')

    def publish_scan(self):

        # Publish lidar_link transform
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'base_link'
        t.child_frame_id = 'lidar_link'
        t.transform.translation.x = 0.1
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.07
        t.transform.rotation.w = 1.0
        self.tf_broadcaster.sendTransform(t)

        # Create laser scan message
        scan = LaserScan()
        scan.header.stamp = self.get_clock().now().to_msg()
        scan.header.frame_id = 'lidar_link'

        # 360 degree scan
        scan.angle_min = 0.0
        scan.angle_max = 2.0 * math.pi
        scan.angle_increment = (2.0 * math.pi) / 360
        scan.range_min = 0.1
        scan.range_max = 10.0
        scan.time_increment = 0.0
        scan.scan_time = 0.1

        # Simulate 360 laser beams with random distances
        # In real life these would come from actual sensor
        scan.ranges = [random.uniform(0.5, 5.0) for _ in range(360)]

        self.scan_pub.publish(scan)

def main(args=None):
    rclpy.init(args=args)
    node = LidarPublisher()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()