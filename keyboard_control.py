import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
import math
import sys
import tty
import termios
import threading

class KeyboardControl(Node):
    def __init__(self):
        super().__init__('keyboard_control')

        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.tf_broadcaster = TransformBroadcaster(self)

        # Robot state
        self.x = 0.0
        self.y = 0.0
        self.angle = 0.0
        self.wheel_pos = 0.0
        self.speed = 0.0
        self.turn = 0.0

        # Save terminal settings
        self.settings = termios.tcgetattr(sys.stdin)

        # Start keyboard thread
        self.key_thread = threading.Thread(target=self.read_keys)
        self.key_thread.daemon = True
        self.key_thread.start()

        # Timer to update robot position
        self.timer = self.create_timer(0.1, self.update)
        self.get_logger().info('Use W/A/S/D to move, Q to quit!')

    def read_keys(self):
        try:
            tty.setraw(sys.stdin.fileno())
            while True:
                key = sys.stdin.read(1).lower()
                if key == 'w':
                    self.speed = 0.05
                    self.turn = 0.0
                elif key == 's':
                    self.speed = -0.05
                    self.turn = 0.0
                elif key == 'a':
                    self.speed = 0.0
                    self.turn = 0.05
                elif key == 'd':
                    self.speed = 0.0
                    self.turn = -0.05
                elif key == 'q':
                    self.get_logger().info('Quitting!')
                    rclpy.shutdown()
                    break
                else:
                    self.speed = 0.0
                    self.turn = 0.0
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)

    def update(self):
        # Update position
        self.angle += self.turn
        self.x += self.speed * math.cos(self.angle)
        self.y += self.speed * math.sin(self.angle)
        self.wheel_pos += self.speed * 10

        # Publish wheel states
        joint_state = JointState()
        joint_state.header.stamp = self.get_clock().now().to_msg()
        joint_state.name = ['left_wheel_joint', 'right_wheel_joint']
        joint_state.position = [self.wheel_pos, self.wheel_pos]
        self.joint_pub.publish(joint_state)

        # Publish transform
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
    node = KeyboardControl()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()