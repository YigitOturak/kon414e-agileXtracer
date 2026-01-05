##!/usr/bin/env python3
#import rclpy
#from rclpy.node import Node
#from geometry_msgs.msg import Twist
#from nav_msgs.msg import Odometry
#import matplotlib.pyplot as plt
#
#class CmdVelPublisher(Node):
#    def __init__(self):
#        super().__init__('cmd_vel_publisher')
#        # Paramlar
#        self.declare_parameter('lin_x', 1.0)
#        self.declare_parameter('ang_z', 0.5)
#        self.declare_parameter('rate_hz', 10.0)
#
#        # Publisher
#        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
#
#        # Odom dinleyici
#        self.xs, self.ys = [], []
#        self.create_subscription(Odometry, '/odom', self.odom_cb, 10)
#
#        # Yayın zamanlayıcı
#        dt = 1.0 / float(self.get_parameter('rate_hz').value)
#        self.timer = self.create_timer(dt, self.tick)
#
#        # Matplotlib kurulumu
#        plt.ion()
#        self.fig, self.ax = plt.subplots()
#        self.line, = self.ax.plot([], [], '-', linewidth=2)
#        self.ax.set_aspect('equal', adjustable='box')
#        self.ax.set_xlabel('x [m]')
#        self.ax.set_ylabel('y [m]')
#        self.ax.grid(True)
#        self.fig.canvas.manager.set_window_title('Odometry XY Path')
#
#    def odom_cb(self, msg: Odometry):
#        p = msg.pose.pose.position
#        self.xs.append(p.x)
#        self.ys.append(p.y)
#
#    def tick(self):
#        # /cmd_vel yayınla
#        msg = Twist()
#        msg.linear.x = float(self.get_parameter('lin_x').value)
#        msg.angular.z = float(self.get_parameter('ang_z').value)
#        self.pub.publish(msg)
#
#        # Grafik güncelle
#        if self.xs:
#            self.line.set_data(self.xs, self.ys)
#            # Dinamik sınırlar
#            xmin, xmax = min(self.xs), max(self.xs)
#            ymin, ymax = min(self.ys), max(self.ys)
#            pad = 0.5
#            self.ax.set_xlim(xmin - pad, xmax + pad)
#            self.ax.set_ylim(ymin - pad, ymax + pad)
#            self.fig.canvas.draw()
#            plt.pause(0.001)  # UI'yi canlı tut
#
#def main():
#    rclpy.init()
#    node = CmdVelPublisher()
#    try:
#        # spin_once + plt.pause beraber çalışsın
#        while rclpy.ok():
#            rclpy.spin_once(node, timeout_sec=0.1)
#    except KeyboardInterrupt:
#        pass
#    finally:
#        node.destroy_node()
#        rclpy.shutdown()
#        # Pencere açık kalsın
#        if plt.get_fignums():
#            plt.ioff()
#            plt.show()
#
#if __name__ == '__main__':
#    main()
#



#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import termios
import tty
import select

class WASDCmdVel(Node):
    def __init__(self):
        super().__init__('wasd_cmd_vel')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.lin_x = 0.0
        self.ang_z = 0.0

        self.step_lin = 0.2
        self.step_ang = 0.1

        # 20 Hz publish
        self.timer = self.create_timer(0.05, self.publish_cmd)

        self.settings = termios.tcgetattr(sys.stdin)
        print(
            "Controls:\n"
            "  w : +linear.x\n"
            "  x : -linear.x\n"
            "  a : +angular.z\n"
            "  d : -angular.z\n"
            "  s : STOP\n"
            "  CTRL+C : exit\n"
        )

    def publish_cmd(self):
        msg = Twist()
        msg.linear.x = float(self.lin_x)
        msg.angular.z = float(self.ang_z)
        self.pub.publish(msg)

    def print_state(self):
        print(
            f"[CMD_VEL] linear.x = {self.lin_x:.2f} m/s | angular.z = {self.ang_z:.2f} rad/s"
        )
        sys.stdout.flush()

    def get_key_nonblocking(self):
        dr, _, _ = select.select([sys.stdin], [], [], 0.0)
        if dr:
            return sys.stdin.read(1)
        return None

    def run(self):
        tty.setcbreak(sys.stdin.fileno())
        try:
            while rclpy.ok():
                rclpy.spin_once(self, timeout_sec=0.05)

                key = self.get_key_nonblocking()
                if key is None:
                    continue

                if key == 'w':
                    self.lin_x += self.step_lin
                elif key == 'x':
                    self.lin_x -= self.step_lin
                elif key == 'a':
                    self.ang_z += self.step_ang
                elif key == 'd':
                    self.ang_z -= self.step_ang
                elif key == 's':
                    self.lin_x = 0.0
                    self.ang_z = 0.0
                elif key == '\x03':
                    break
                else:
                    continue

                # 🔴 TUŞA BASILDIĞINDA ANLIK DURUM
                self.print_state()

        finally:
            self.lin_x = 0.0
            self.ang_z = 0.0
            self.publish_cmd()
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
            print("\nRobot stopped.")

def main():
    rclpy.init()
    node = WASDCmdVel()
    node.run()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
