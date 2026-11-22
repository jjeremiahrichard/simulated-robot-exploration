# HW4 demonstration recording

OpenAI Codex (GPT-6) carried out the live demonstrations on November 21,
2026. It checked the project and installed copies, initialized Cyclone DDS,
and verified that the current desktop could capture an actual RViz window.
GStreamer captured the RViz client window through XWayland. FFmpeg encoded
the footage to H.264 MP4 with yuv420p. The previous recorder helpers were
left in place and were unused for these demonstrations.

For the manual run, Codex inspected a snapshot of the live occupancy grid
and the robot transform. It chose an initial waypoint at \((-3, 0)\), then
used the updated map and pose to choose \((-4, 5)\) farther along the corridor.
Both action goals were sent to Nav2 through `NavigateToPose`. The second
goal preempted the first and succeeded. In the footage, the mapped free
space opens up between the central divider and the outer wall. The fixed
RViz view shows the change in robot position and the green planned path.

For the autonomous run, Codex started a fresh simulation with
`explore.launch.xml`. The first launch's Nav2 container started without
loading its navigation components. The recording run used a temporary
ROS domain and Gazebo partition, and Nav2 came up normally. The existing
`explore` node selected every autonomous goal. Codex used RViz footage,
launch logs, odometry, plan messages, and occupancy-grid growth to check
the results.

Codex used the existing launch files, exploration algorithm, navigation
parameters, and RViz configuration. The existing map shader error also
appeared on these runs. The captured frames showed the map updates,
costmaps, robot, and planned path, so no rendering settings needed editing.

The final manual recording is 69.00 seconds. The final autonomous recording
is 111.67 seconds. Both are 1916×1036. The autonomous run completed two
goals, then moved toward a third goal before Nav2 aborted it for lack of
progress. The explorer selected another goal just before shutdown. Odometry
and live map messages corroborated the robot's motion and map development.
The autonomous map grew from 14,526 free cells at startup to 125,768 free
cells in the saved map. Nav2's `map_saver_cli` wrote the PGM and YAML.
The original pair was backed up outside the repository.

Codex fully decoded both delivered MP4s and reviewed frames sampled
throughout each video. The manual MP4 trims idle footage at the start and
end while preserving both goal attempts. The autonomous MP4 includes the
later stall and recovery attempts. The README records the launch commands,
algorithm, and local video locations.
