# Simulated mobile robot exploration and mapping

[**View this project on my portfolio →**](https://jjeremiahrichard.github.io/-Engineering-Portfolio/projects/navigation/) · [Exploration node](nubot_nav/nubot_nav/explore.py) · [Map metadata](maps/explored_map.yaml)

A simulated Nubot mapped corridors in Gazebo by choosing destinations from its growing occupancy grid. I built the ROS 2 exploration node and configured the Nav2 and SLAM Toolbox launch workflow for Northwestern ME450 Homework 4.

## Autonomous exploration and mapping

![RViz showing the simulated robot selecting goals and mapping the surrounding corridors](media/autonomous.gif)

[Full RViz recording · MP4 · 1 min 52 sec](media/autonomous.mp4)

## Manual navigation and corridor mapping

![RViz showing the robot navigating to manually selected goals as the corridor map grows](media/manual.gif)

[Full RViz recording · MP4 · 1 min 9 sec](media/manual.mp4)

## How the robot picks a destination

A free grid cell can sit too close to a wall for the robot to fit. For each request, my node samples up to 500 cells, converts their centers into map coordinates and accepts the first free cell 2–6 m away that passes a clearance check. It rejects cells whose 1.3 m clearance circle crosses the map boundary or contains a known obstacle with occupancy of at least 50.

Unknown neighbors can pass that check. Nav2 still has to find a route. SLAM Toolbox updates the map as the simulated robot moves. The node waits for the current request to finish before trying again. Random sampling can revisit familiar corridors and leave others unexplored.

## Build

Use ROS 2 Lyrical with Gazebo, RViz and Cyclone DDS. Put this repository and the course [Nubot package](https://github.com/m-elwin/nubot/tree/c21dbe599f22e18881f56ed39fe9be5947190156) under the workspace’s src directory. From the workspace root run

```bash
source /opt/ros/lyrical/setup.bash
rosdep install --from-paths src --ignore-src -y
colcon build --packages-up-to nubot_nav
source install/setup.bash
```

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

   Look for “Exploring toward” messages and watch the occupancy grid expand in RViz. The included saved map uses 0.05 m cells.

## Configuration

Both launch files accept a `world` argument and default to `nubot_simple.sdf`.

Nav2 settings are stored in `nubot_nav/config/nav2_params.yaml`. The robot uses a circular radius of 1.3 m and an inflation radius of 1.5 m.

SLAM settings are stored in `nubot_nav/config/slam.yaml`. RViz displays are stored in `nubot_nav/config/navigation.rviz`.

The node parameters `robot_radius` and `goal_distance` control obstacle clearance and maximum sampling distance. They are set in `nubot_nav/launch/explore.launch.xml`.

The saved autonomous map is stored in `maps/explored_map.yaml` and `maps/explored_map.pgm`.

## Citations

Refer to [citations.txt](citations.txt).
