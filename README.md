# `wei_pw9_feleves` – Dízel gépjármű-diagnosztikai szimulátor
ROS 2 Python package. [![Static Badge](https://img.shields.io/badge/ROS_2-Humble-34aec5)](https://docs.ros.org/en/humble/)

Dízel gépjármű-diagnosztikai és telemetria-szimulátor ROS 2 Humble környezetben. A rendszer valós időben generálja a főbb motorszenzorok jeleit, határértékek és üzemi összefüggések alapján kiértékeli a részegységek állapotát, majd színkódolt 3D komponensekkel és dinamikus telemetria-oszlopokkal jeleníti meg az eredményt RViz2-ben.

## Rendszerarchitektúra

A csomag három egymással kommunikáló ROS 2 Python node-ból épül fel:

1. **`vehicle_sensor_sim`**: 10 Hz-es frekvenciával publikálja a szimulált dízelmotor szenzoradatait (fordulatszám, hűtővíz-hőmérséklet, turbónyomás, akkumulátorfeszültség). Élőben módosítható ROS 2 paramétereken keresztül (`rqt_reconfigure` vagy `ros2 param set`) hibaállapotok injektálhatók.
2. **`diagnostic_evaluator`**: Feliratkozik a nyers szenzoradatokra, kiértékeli az egyes alrendszerek állapotát (`0 = OK`, `1 = Figyelmeztetés`, `2 = Kritikus hiba`), hibakódokat rendel hozzájuk (`P0217`, `P0299`, `P0562`), és publikálja az állapotvektort, valamint a szöveges jelentést.
3. **`rviz_marker_visualizer`**: 5 Hz-es ütemezéssel `visualization_msgs/MarkerArray` üzeneteket állít elő RViz2 számára: a motortér elemeit (motorblokk, hűtőrendszer, turbófeltöltő, akkumulátor) és a mellettük elhelyezett 3D telemetria-oszlopokat valós időben zöld, sárga vagy piros színnel jeleníti meg.

### Topicok és paraméterek

| Típus | Név | Üzenettípus | Leírás |
| :--- | :--- | :--- | :--- |
| Topic | `/vehicle/telemetry` | `std_msgs/Float32MultiArray` | `[RPM, hűtővíz (°C), turbónyomás (bar), feszültség (V)]` |
| Topic | `/vehicle/diag_status` | `std_msgs/Int32MultiArray` | `[összesített, hűtés, turbó, töltés]` állapotkódok (`0..2`) |
| Topic | `/vehicle/diag_text` | `std_msgs/String` | Szöveges diagnosztikai összefoglaló és aktív hibakódok |
| Topic | `/vehicle/diag_markers` | `visualization_msgs/MarkerArray` | 3D motortér markerek, lebegő feliratok és mérőoszlopok |
| Paraméter | `fault_overheat` | `bool` | Hűtővíz-túlmelegedés (`P0217`) szimulálása |
| Paraméter | `fault_boost_leak` | `bool` | Turbónyomás-vesztés (`P0299`) szimulálása |
| Paraméter | `fault_low_voltage` | `bool` | Alacsony töltőfeszültség (`P0562`) szimulálása |

## Telepítés és fordítás

A csomag a `~/ros2_ws/` munkaterületet feltételezi:

```bash
cd ~/ros2_ws/src
git clone [https://github.com/400decka/wei_pw9_feleves.git](https://github.com/400decka/wei_pw9_feleves.git)
cd ~/ros2_ws
colcon build --packages-select wei_pw9_feleves
source ~/ros2_ws/install/setup.bash
```

## Használat és élő hibatesztelés

A teljes szimuláció, az RViz2 3D nézet és a grafikus hibavezérlő (`rqt_reconfigure`) egyetlen launch fájllal indítható:

```bash
ros2 launch wei_pw9_feleves diesel_diag.launch.py
```

Parancssorból is kapcsolhatók a hibák futás közben:

```bash
ros2 param set /vehicle_sensor_sim fault_boost_leak true
ros2 param set /vehicle_sensor_sim fault_boost_leak false
```

## Működési képek és csomópont-gráf

### Normál üzemi állapot (RViz2)
![Normál állapot](img/rviz_ok.png)

### Aktív hibaállapot – turbónyomás-esés (RViz2)
![Hiba állapot](img/rviz_fault.png)

### ROS 2 csomópontok és topicok kapcsolata (`rqt_graph`)
![rqt_graph](img/rqt_graph.png)