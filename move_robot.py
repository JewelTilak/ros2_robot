import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
import math

class MoveRobot(Node):
    def __init__(self):
        super().__init__('move_robot')

        # Publishers
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.tf_broadcaster = TransformBroadcaster(self)

        # Robot state
        self.x = 0.0
        self.y = 0.0
        self.angle = 0.0
        self.wheel_pos = 0.0

        # Timer — runs every 0.1 seconds
        self.timer = self.create_timer(0.1, self.update)
        self.get_logger().info('Robot is moving!')

    def update(self):
        # Move forward and turn in a circle
        self.x += 0.01 * math.cos(self.angle)
        self.y += 0.01 * math.sin(self.angle)
        self.angle += 0.02
        self.wheel_pos += 0.1

        # Publish wheel spinning
        joint_state = JointState()
        joint_state.header.stamp = self.get_clock().now().to_msg()
        joint_state.name = ['left_wheel_joint', 'right_wheel_joint']
        joint_state.position = [self.wheel_pos, self.wheel_pos]
        self.joint_pub.publish(joint_state)

        # Publish robot position (odom -> base_link)
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.translation.z = 0.0
        t.transform.rotation.z = math.sin(self.angle / 2)
        t.transform.rotation.w = math.cos(self.angle / 2)
        self.tf_broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    node = MoveRobot()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()