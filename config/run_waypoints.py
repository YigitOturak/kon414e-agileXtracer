#!/usr/bin/env python3
import yaml
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose


STATUS = {
    0: "UNKNOWN",
    1: "ACCEPTED",
    2: "EXECUTING",
    3: "CANCELING",
    4: "SUCCEEDED",
    5: "CANCELED",
    6: "ABORTED",
}


class WaypointRunner(Node):
    def __init__(self, wp_file: str):
        super().__init__('waypoint_runner_nav_to_pose')
        self._client = ActionClient(self, NavigateToPose, '/navigate_to_pose')
        self._wp_file = wp_file

    def load_poses(self):
        with open(self._wp_file, 'r') as f:
            data = yaml.safe_load(f)

        frame_id = data.get('frame_id', 'map')
        poses = []
        for p in data['poses']:
            ps = PoseStamped()
            ps.header.frame_id = frame_id
            ps.pose.position.x = float(p['x'])
            ps.pose.position.y = float(p['y'])
            ps.pose.position.z = float(p.get('z', 0.0))
            ps.pose.orientation.x = float(p.get('qx', 0.0))
            ps.pose.orientation.y = float(p.get('qy', 0.0))
            ps.pose.orientation.z = float(p.get('qz', 0.0))
            ps.pose.orientation.w = float(p.get('qw', 1.0))
            poses.append(ps)
        return poses

    def run(self):
        poses = self.load_poses()
        if not poses:
            self.get_logger().error("No poses in YAML.")
            return 1

        if not self._client.wait_for_server(timeout_sec=10.0):
            self.get_logger().error("Action server /navigate_to_pose not available.")
            return 2

        for i, ps in enumerate(poses):
            ps.header.stamp = self.get_clock().now().to_msg()

            goal = NavigateToPose.Goal()
            goal.pose = ps

            self.get_logger().info(f"[{i+1}/{len(poses)}] Sending goal: x={ps.pose.position.x:.3f}, y={ps.pose.position.y:.3f}")
            send_future = self._client.send_goal_async(goal)
            rclpy.spin_until_future_complete(self, send_future)
            goal_handle = send_future.result()

            if not goal_handle or not goal_handle.accepted:
                self.get_logger().error(f"[{i+1}/{len(poses)}] Goal rejected.")
                return 10

            result_future = goal_handle.get_result_async()
            rclpy.spin_until_future_complete(self, result_future)
            wrapped = result_future.result()
            status_code = int(wrapped.status)

            self.get_logger().info(f"[{i+1}/{len(poses)}] Result: {STATUS.get(status_code, status_code)}")

            if status_code != 4:
                self.get_logger().error(f"Stopping: waypoint {i} failed.")
                return 20 + status_code

        self.get_logger().info("All waypoints completed.")
        return 0


def main():
    rclpy.init()
    node = WaypointRunner('/home/yigit/tracer_ws/config/waypoints.yaml')
    rc = node.run()
    node.destroy_node()
    rclpy.shutdown()
    raise SystemExit(rc)


if __name__ == '__main__':
    main()
