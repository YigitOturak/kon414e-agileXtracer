#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from message_filters import Subscriber, ApproximateTimeSynchronizer
from rtabmap_msgs.msg import RGBDImage, RGBDImages


class RGBD2Mux(Node):
    def __init__(self):
        super().__init__("rgbd2_mux")

        self.declare_parameter("in0", "/zed2i/rgbd_image")
        self.declare_parameter("in1", "/d435i/rgbd_image")
        self.declare_parameter("out", "/rgbd_images")
        self.declare_parameter("queue_size", 50)
        self.declare_parameter("slop", 0.25)

        in0 = self.get_parameter("in0").value
        in1 = self.get_parameter("in1").value
        out = self.get_parameter("out").value
        qs  = int(self.get_parameter("queue_size").value)
        sl  = float(self.get_parameter("slop").value)

        self.pub = self.create_publisher(RGBDImages, out, 10)

        self.sub0 = Subscriber(self, RGBDImage, in0)
        self.sub1 = Subscriber(self, RGBDImage, in1)

        self.sync = ApproximateTimeSynchronizer(
            [self.sub0, self.sub1],
            queue_size=qs,
            slop=sl,
            allow_headerless=False
        )
        self.sync.registerCallback(self.cb)

        self.get_logger().info(f"in0={in0}")
        self.get_logger().info(f"in1={in1}")
        self.get_logger().info(f"out={out}")
        self.get_logger().info(f"queue_size={qs}, slop={sl}")

    def cb(self, a: RGBDImage, b: RGBDImage):
        msg = RGBDImages()

        # Header: daha yeni timestamp’i seç
        msg.header = a.header
        if (b.header.stamp.sec > a.header.stamp.sec) or (
            b.header.stamp.sec == a.header.stamp.sec and
            b.header.stamp.nanosec > a.header.stamp.nanosec
        ):
            msg.header = b.header

        msg.rgbd_images = [a, b]
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = RGBD2Mux()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
