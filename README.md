# `wei_pw9_feleves` package
ROS 2 Python package. [![Static Badge](https://img.shields.io/badge/ROS_2-Humble-34aec5)](https://docs.ros.org/en/humble/)

Dízel gépjármű-diagnosztikai szimulátor ROS 2 Humble környezetben, amely folyamatosan változó motorszenzor-adatokat generál, kiértékeli az üzemi és hibás állapotokat, majd színkódolt 3D markerekkel jeleníti meg azokat RViz2-ben.

## Packages and build

It is assumed that the workspace is `~/ros2_ws/`.

### Clone the package
```bash
cd ~/ros2_ws/src
git clone [https://github.com/400decka/wei_pw9_feleves.git](https://github.com/400decka/wei_pw9_feleves.git)
```

### Build ROS 2 package
```bash
cd ~/ros2_ws
colcon build --packages-select wei_pw9_feleves --symlink-install
```

<details>
<summary>Don't forget to source before ROS commands.</summary>

```bash
source ~/ros2_ws/install/setup.bash
```
</details>

### Launch simulation
```bash
ros2 launch wei_pw9_feleves diesel_diag.launch.py
```