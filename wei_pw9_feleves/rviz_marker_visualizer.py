"""RViz2 3D marker visualizer node for diesel engine diagnostics."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, Int32MultiArray, String
from visualization_msgs.msg import Marker, MarkerArray


class RvizMarkerVisualizer(Node):
    """Publishes color-coded 3D engine components and telemetry bars to RViz2."""

    def __init__(self):
        super().__init__('rviz_marker_visualizer')

        self.sub_telemetry = self.create_subscription(
            Float32MultiArray,
            '/vehicle/telemetry',
            self.telemetry_callback,
            10
        )
        self.sub_status = self.create_subscription(
            Int32MultiArray,
            '/vehicle/diag_status',
            self.status_callback,
            10
        )
        self.sub_text = self.create_subscription(
            String,
            '/vehicle/diag_text',
            self.text_callback,
            10
        )

        self.pub_markers = self.create_publisher(
            MarkerArray,
            '/vehicle/diag_markers',
            10
        )

        self.telemetry = [1500.0, 90.0, 0.9, 14.1]
        self.states = [0, 0, 0, 0]
        self.diag_text = 'Varakozas diagnosztikai adatokra...'

        self.timer = self.create_timer(0.2, self.publish_markers)
        self.get_logger().info('RViz2 3D marker vizualizator elindult.')

    def telemetry_callback(self, msg):
        """Store latest raw sensor values."""
        if len(msg.data) >= 4:
            self.telemetry = list(msg.data[:4])

    def status_callback(self, msg):
        """Store latest component health codes."""
        if len(msg.data) >= 4:
            self.states = list(msg.data[:4])

    def text_callback(self, msg):
        """Store latest diagnostic summary string."""
        self.diag_text = msg.data

    def get_state_color(self, state):
        """Return (r, g, b) tuple based on health state."""
        if state == 2:
            return (0.95, 0.15, 0.15)  # Piros - Kritikus hiba
        if state == 1:
            return (0.95, 0.80, 0.10)  # Sarga - Figyelmeztetes
        return (0.15, 0.85, 0.25)      # Zold - Normal uzem

    def create_base_marker(self, marker_id, shape, pos, scale, rgb):
        """Create a basic geometric marker in the map frame."""
        marker = Marker()
        marker.header.frame_id = 'map'
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = 'diesel_engine'
        marker.id = marker_id
        marker.type = shape
        marker.action = Marker.ADD

        marker.pose.position.x = float(pos[0])
        marker.pose.position.y = float(pos[1])
        marker.pose.position.z = float(pos[2])
        marker.pose.orientation.w = 1.0

        marker.scale.x = float(scale[0])
        marker.scale.y = float(scale[1])
        marker.scale.z = float(scale[2])

        marker.color.r = float(rgb[0])
        marker.color.g = float(rgb[1])
        marker.color.b = float(rgb[2])
        marker.color.a = 0.90
        return marker

    def create_label(self, marker_id, pos, text, rgb=(1.0, 1.0, 1.0), size=0.18):
        """Create a floating 3D text label."""
        marker = self.create_base_marker(
            marker_id, Marker.TEXT_VIEW_FACING, pos, (size, size, size), rgb
        )
        marker.text = text
        return marker

    def add_bar_gauge(self, marker_array, base_id, x_pos, y_pos, ratio, rgb, label):
        """Add a vertical 3D bar gauge whose height scales with sensor value."""
        clamped = max(0.08, min(1.0, float(ratio)))
        height = clamped * 1.4
        bar = self.create_base_marker(
            base_id,
            Marker.CUBE,
            (x_pos, y_pos, height / 2.0),
            (0.22, 0.22, height),
            rgb
        )
        marker_array.markers.append(bar)
        marker_array.markers.append(
            self.create_label(base_id + 20, (x_pos, y_pos, height + 0.18), label, rgb, 0.15)
        )

    def publish_markers(self):
        """Build and publish 3D vehicle components, telemetry bars, and labels."""
        overall, cooling, turbo, battery = self.states
        rpm, coolant, boost_bar, voltage = self.telemetry
        marker_array = MarkerArray()

        # 1. Alvaz / motorter alaplap
        chassis = self.create_base_marker(
            0, Marker.CUBE, (0.0, 0.0, -0.05), (2.4, 1.4, 0.08), (0.35, 0.38, 0.42)
        )
        marker_array.markers.append(chassis)

        # 2. Motorblokk
        engine_rgb = self.get_state_color(overall)
        engine = self.create_base_marker(
            1, Marker.CUBE, (0.0, 0.0, 0.32), (0.95, 0.55, 0.65), engine_rgb
        )
        marker_array.markers.append(engine)
        marker_array.markers.append(
            self.create_label(11, (0.0, 0.0, 0.80), 'DIZEL MOTORBLOKK')
        )

        # 3. Hutorendszer / radiator
        cool_rgb = self.get_state_color(cooling)
        radiator = self.create_base_marker(
            2, Marker.CUBE, (0.85, 0.0, 0.32), (0.14, 0.85, 0.60), cool_rgb
        )
        marker_array.markers.append(radiator)
        marker_array.markers.append(
            self.create_label(12, (0.85, 0.0, 0.78), 'HUTORENDSZER')
        )

        # 4. Turbofeltolto
        turbo_rgb = self.get_state_color(turbo)
        turbo_unit = self.create_base_marker(
            3, Marker.CYLINDER, (-0.10, -0.52, 0.32), (0.34, 0.34, 0.36), turbo_rgb
        )
        marker_array.markers.append(turbo_unit)
        marker_array.markers.append(
            self.create_label(13, (-0.10, -0.52, 0.68), 'TURBO')
        )

        # 5. Akkumulator / toltes
        batt_rgb = self.get_state_color(battery)
        battery_box = self.create_base_marker(
            4, Marker.CUBE, (-0.75, 0.42, 0.25), (0.36, 0.26, 0.30), batt_rgb
        )
        marker_array.markers.append(battery_box)
        marker_array.markers.append(
            self.create_label(14, (-0.75, 0.42, 0.58), 'AKKUMULATOR')
        )

        # 6. Lebego allapotjelzo gomb es osszefoglalo szoveg
        beacon = self.create_base_marker(
            5, Marker.SPHERE, (0.0, 0.0, 1.25), (0.28, 0.28, 0.28), engine_rgb
        )
        marker_array.markers.append(beacon)
        marker_array.markers.append(
            self.create_label(15, (0.0, 0.0, 1.62), self.diag_text, engine_rgb, 0.20)
        )

        # 7. Dinamikus 3D telemetria oszlopdiagramok a motorter mellett
        self.add_bar_gauge(
            marker_array, 30, 0.85, 1.35, rpm / 3500.0,
            (0.20, 0.65, 0.95), f'RPM: {rpm:.0f}'
        )
        self.add_bar_gauge(
            marker_array, 31, 0.30, 1.35, coolant / 120.0,
            cool_rgb, f'{coolant:.1f} C'
        )
        self.add_bar_gauge(
            marker_array, 32, -0.25, 1.35, boost_bar / 1.8,
            turbo_rgb, f'{boost_bar:.2f} bar'
        )
        self.add_bar_gauge(
            marker_array, 33, -0.80, 1.35, voltage / 15.0,
            batt_rgb, f'{voltage:.2f} V'
        )

        self.pub_markers.publish(marker_array)


def main(args=None):
    """Initialize and spin the RViz2 marker visualizer node."""
    rclpy.init(args=args)
    node = RvizMarkerVisualizer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()