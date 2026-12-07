"""Diesel engine telemetry simulator node."""

import math
import random

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray


class VehicleSensorSim(Node):
    """Publishes simulated diesel engine sensor values."""

    def __init__(self):
        super().__init__('vehicle_sensor_sim')

        # Parameterek deklaralasa (eloben modositva szimulalhato veluk hiba)
        self.declare_parameter('fault_overheat', False)
        self.declare_parameter('fault_low_voltage', False)
        self.declare_parameter('fault_boost_leak', False)

        # Szenzoradatok publikalasa egy tomb uzenetben (10 Hz)
        self.pub_telemetry = self.create_publisher(
            Float32MultiArray,
            '/vehicle/telemetry',
            10
        )

        # Belso allapotvaltozok alaphelyzetbe allitasa
        self.sim_time = 0.0
        self.coolant_temp = 45.0
        self.timer = self.create_timer(0.1, self.timer_callback)

        self.get_logger().info('Diesel szenzor szimulator elindult.')

    def timer_callback(self):
        """Generate and publish engine sensor data periodically."""
        self.sim_time += 0.1

        # Parameterek kiolvasasa
        overheat = self.get_parameter('fault_overheat').value
        low_volt = self.get_parameter('fault_low_voltage').value
        boost_leak = self.get_parameter('fault_boost_leak').value

        # Fordulatszam (RPM) hullamzo terheles szimulalasa + kis zaj
        base_rpm = 1850.0 + 750.0 * math.sin(self.sim_time * 0.4)
        rpm = base_rpm + random.uniform(-25.0, 25.0)

        # Hutoviz homerseklet fokozatos melegedese uzemi 90 C-ra (vagy tulmelegedes)
        target_temp = 112.0 if overheat else 90.0
        self.coolant_temp += (target_temp - self.coolant_temp) * 0.03
        coolant = self.coolant_temp + random.uniform(-0.3, 0.3)

        # Turbonyomas (bar) fordulatszam fuggvenyeben
        if boost_leak:
            boost_bar = 0.35 + random.uniform(-0.03, 0.03)
        else:
            boost_bar = 0.8 + (rpm - 1100.0) / 1800.0 + random.uniform(-0.02, 0.02)
            boost_bar = max(0.5, boost_bar)

        # Akkumulator / generator toltesfeszultseg (V)
        if low_volt:
            voltage = 11.4 + random.uniform(-0.1, 0.1)
        else:
            voltage = 14.1 + random.uniform(-0.08, 0.08)

        # Uzenet osszeallitasa: [rpm, coolant_temp, boost_bar, voltage]
        msg = Float32MultiArray()
        msg.data = [
            float(round(rpm, 1)),
            float(round(coolant, 1)),
            float(round(boost_bar, 2)),
            float(round(voltage, 2)),
        ]
        self.pub_telemetry.publish(msg)


def main(args=None):
    """Initialize and spin the sensor simulator node."""
    rclpy.init(args=args)
    node = VehicleSensorSim()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()