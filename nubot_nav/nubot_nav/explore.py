# BEGIN_CITATION [1]
"""
Explore a map by sending random navigation goals.

ROS interface
-------------
Subscribes to map (nav_msgs/msg/OccupancyGrid) for occupancy data.
Calls navigate_to_pose (nav2_msgs/action/NavigateToPose) to drive to goals.
Uses the map to base_footprint transform for the robot position.
The robot_radius float parameter sets obstacle clearance in meters.
The goal_distance float parameter sets maximum goal distance in meters.

"""
import math
import random

from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from rclpy.time import Time
from tf2_ros import Buffer, TransformException, TransformListener


class Explore(Node):
    """Send one random navigation goal at a time."""

    def __init__(self):
        """Initialize the map subscription, transforms, and action client."""
        super().__init__('explore')
        self.declare_parameter('robot_radius', 1.3)
        self.declare_parameter('goal_distance', 6.0)
        self.map = None
        self.busy = False
        self.client = ActionClient(
            self, NavigateToPose, 'navigate_to_pose')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        qos = QoSProfile(
            depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.subscription = self.create_subscription(
            OccupancyGrid, 'map', self.receive_map, qos)
        self.timer = self.create_timer(1.0, self.choose_goal)
        self.get_logger().info('Waiting for the map and Nav2.')

    def receive_map(self, message):
        """Store the latest OccupancyGrid message."""
        self.map = message

    def clear_of_obstacles(self, column, row):
        """Return whether a cell has clearance from known obstacles."""
        info = self.map.info
        radius = self.get_parameter('robot_radius').value
        cells = math.ceil(radius / info.resolution)
        for dy in range(-cells, cells + 1):
            for dx in range(-cells, cells + 1):
                if math.hypot(dx, dy) * info.resolution > radius:
                    continue
                x = column + dx
                y = row + dy
                if not (0 <= x < info.width and 0 <= y < info.height):
                    return False
                if self.map.data[y * info.width + x] >= 50:
                    return False
        return True

    def choose_goal(self):
        """Sample a free cell when no navigation request is running."""
        if self.busy or self.map is None:
            return
        if not self.client.server_is_ready():
            return
        frame = self.map.header.frame_id
        try:
            transform = self.tf_buffer.lookup_transform(
                frame, 'base_footprint', Time())
        except TransformException:
            return

        robot_x = transform.transform.translation.x
        robot_y = transform.transform.translation.y
        info = self.map.info
        orientation = info.origin.orientation
        yaw = math.atan2(
            2.0 * (orientation.w * orientation.z
                   + orientation.x * orientation.y),
            1.0 - 2.0 * (orientation.y ** 2 + orientation.z ** 2))
        maximum = self.get_parameter('goal_distance').value

        for _ in range(500):
            column = random.randrange(info.width)
            row = random.randrange(info.height)
            if self.map.data[row * info.width + column] != 0:
                continue
            local_x = (column + 0.5) * info.resolution
            local_y = (row + 0.5) * info.resolution
            x = (info.origin.position.x + math.cos(yaw) * local_x
                 - math.sin(yaw) * local_y)
            y = (info.origin.position.y + math.sin(yaw) * local_x
                 + math.cos(yaw) * local_y)
            distance = math.hypot(x - robot_x, y - robot_y)
            if not 2.0 <= distance <= maximum:
                continue
            if not self.clear_of_obstacles(column, row):
                continue

            goal = NavigateToPose.Goal()
            goal.pose.header.frame_id = frame
            goal.pose.header.stamp = self.get_clock().now().to_msg()
            goal.pose.pose.position.x = x
            goal.pose.pose.position.y = y
            heading = math.atan2(y - robot_y, x - robot_x)
            goal.pose.pose.orientation.z = math.sin(heading / 2.0)
            goal.pose.pose.orientation.w = math.cos(heading / 2.0)
            self.busy = True
            self.get_logger().info(f'Exploring toward ({x:.2f}, {y:.2f})')
            future = self.client.send_goal_async(goal)
            future.add_done_callback(self.goal_response)
            return

        self.get_logger().debug('No suitable goal found in this sample.')

    def goal_response(self, future):
        """Wait for an accepted goal or retry a rejected request."""
        try:
            handle = future.result()
            if not handle.accepted:
                self.get_logger().warning('Goal rejected; choosing another.')
                self.busy = False
                return
            result = handle.get_result_async()
            result.add_done_callback(self.goal_finished)
        except Exception as error:
            self.get_logger().error(f'Goal request failed: {error}')
            self.busy = False

    def goal_finished(self, future):
        """Report the result and allow the next random goal."""
        try:
            result = future.result()
            self.get_logger().info(
                f'Goal finished with status {result.status}; choosing another.')
        except Exception as error:
            self.get_logger().error(f'Goal result failed: {error}')
        self.busy = False


def main(args=None):
    """Run exploration until interrupted."""
    rclpy.init(args=args)
    node = Explore()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
# END_CITATION
