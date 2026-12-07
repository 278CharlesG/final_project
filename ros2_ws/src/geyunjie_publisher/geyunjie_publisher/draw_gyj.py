import math
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.srv import SetPen, TeleportAbsolute

class DrawInitials(Node):
    def __init__(self):
        super().__init__('draw_gyj')
        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pen_cli = self.create_client(SetPen, '/turtle1/set_pen')
        self.tp_cli = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        while not self.pen_cli.wait_for_service(timeout_sec=1.0):
            pass
        while not self.tp_cli.wait_for_service(timeout_sec=1.0):
            pass

    def set_pen(self, off=False):
        req = SetPen.Request()
        req.r, req.g, req.b, req.width = 255, 255, 255, 3
        req.off = 1 if off else 0
        rclpy.spin_until_future_complete(self, self.pen_cli.call_async(req))

    def move_to(self, x, y, theta=0.0):
        self.set_pen(off=True)
        req = TeleportAbsolute.Request()
        req.x, req.y, req.theta = float(x), float(y), float(theta)
        rclpy.spin_until_future_complete(self, self.tp_cli.call_async(req))
        self.set_pen(off=False)

    def drive(self, lin_x, ang_z, duration):
        msg = Twist()
        msg.linear.x = float(lin_x)
        msg.angular.z = float(ang_z)
        end_time = time.time() + duration
        while time.time() < end_time:
            self.pub.publish(msg)
            time.sleep(0.05)
        self.pub.publish(Twist())
        time.sleep(0.2)

    def run(self):
        # 1. 画字母 G
        self.move_to(3.2, 6.8, math.pi)
        self.drive(1.5, 0.0, 0.8)          # 顶部横线
        self.drive(0.0, math.pi / 2, 1.0)  # 左转向下
        self.drive(1.5, 0.0, 1.4)          # 左侧竖线
        self.drive(0.0, math.pi / 2, 1.0)  # 左转向右
        self.drive(1.5, 0.0, 0.8)          # 底部横线
        self.drive(0.0, math.pi / 2, 1.0)  # 左转向上
        self.drive(1.5, 0.0, 0.7)          # 右下短竖
        self.drive(0.0, math.pi / 2, 1.0)  # 左转向内
        self.drive(1.5, 0.0, 0.45)         # 中间内折横线

        # 2. 画字母 Y
        self.move_to(4.6, 6.8, -math.pi / 3)
        self.drive(1.5, 0.0, 0.8)          # 左上斜线到中心
        self.move_to(6.2, 6.8, -2 * math.pi / 3)
        self.drive(1.5, 0.0, 0.8)          # 右上斜线到中心
        self.move_to(5.4, 5.75, -math.pi / 2)
        self.drive(1.5, 0.0, 0.7)          # 下半部分竖线

        # 3. 画字母 J
        self.move_to(8.2, 6.8, -math.pi / 2)
        self.drive(1.5, 0.0, 1.1)          # 右侧主竖线
        self.drive(1.2, -math.pi, 1.0)     # 底部半圆弧勾

def main(args=None):
    rclpy.init(args=args)
    node = DrawInitials()
    node.run()
    node.destroy_node()
    rclpy.shutdown()