# ME450 Embedded Systems Homework 4
Author: Jeremiah Richard

This package uses Nav2 and SLAM Toolbox to navigate and map an environment with the simulated Nubot in Gazebo. RViz displays the robot, map, global and local costmaps, and planned path.

## Quickstart

With the ROS 2 Lyrical workspace sourced and `nubot` installed, choose one mode at a time.

1. Launch Gazebo, RViz, SLAM, and Nav2 for manual exploration:

   ```bash
   export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
   ros2 launch nubot_nav manual_explore.launch.xml
   ```

   After `/bt_navigator` is active, send individual navigation goals in the `map` frame. For example:

   ```bash
   ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose \
   "{pose: {header: {frame_id: map}, pose: {position: {x: 2.0, y: 0.0}, orientation: {w: 1.0}}}}" --feedback
   ```

   Choose goal coordinates in clear mapped space.

2. Launch autonomous exploration instead:

   ```bash
   export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
   ros2 launch nubot_nav explore.launch.xml
   ```

3. Video demonstrating manual navigation and corridor mapping:

   https://github.com/user-attachments/assets/acce81ec-d0f9-445d-8e9e-3c3bdfa350c3

4. Video demonstrating autonomous exploration and mapping:

   https://github.com/user-attachments/assets/dcb66a2f-1f3a-4c4a-bcc1-6228572b8430

## Configuration

Both launch files accept a `world` argument and default to `nubot_simple.sdf`.

Nav2 settings are stored in `nubot_nav/config/nav2_params.yaml`. The robot uses a circular radius of 1.3 m and an inflation radius of 1.5 m.

SLAM settings are stored in `nubot_nav/config/slam.yaml`. RViz displays are stored in `nubot_nav/config/navigation.rviz`.

The `explore` node uses random exploration. It samples free map cells between 2 and 6 m from the robot, rejects locations too close to known obstacles, and sends one navigation goal at a time. After a goal finishes or is rejected, it selects another location. Complete map coverage is not guaranteed.

The node parameters `robot_radius` and `goal_distance` control obstacle clearance and maximum sampling distance. They are set in `nubot_nav/launch/explore.launch.xml`.

The saved autonomous map is stored in `maps/explored_map.yaml` and `maps/explored_map.pgm`.

## Citations

AI assistance and external resources are documented in [citations.txt](citations.txt).