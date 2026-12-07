"""Diesel engine diagnostic evaluator node."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, Int32MultiArray, String


class DiagnosticEvaluator(Node):
    """Evaluates engine sensor telemetry and publishes fault states."""

    def __init__(self):
        super().__init__('diagnostic_evaluator')

        # Feliratkozas a szenzoradatokra
        self.sub_telemetry = self.create_subscription(
            Float32MultiArray,
            '/vehicle/telemetry',
            self.telemetry_callback,
            10
        )

        # Allapotkodok publikalasa: [overall, cooling, turbo, battery]
        # 0 = OK (zold), 1 = Warning (sarga), 2 = Fault (piros)
        self.pub_status = self.create_publisher(
            Int32MultiArray,
            '/vehicle/diag_status',
            10
        )

        # Szoveges diagnosztikai uzenet publikalasa
        self.pub_text = self.create_publisher(
            String,
            '/vehicle/diag_text',
            10
        )

        self.last_overall = -1
        self.get_logger().info('Diagnosztikai kiertekelo node elindult.')

    def telemetry_callback(self, msg):
        """Evaluate incoming sensor values against diesel thresholds."""
        if len(msg.data) < 4:
            return

        rpm, coolant, boost_bar, voltage = msg.data[0], msg.data[1], msg.data[2], msg.data[3]
        faults = []

        # 1. Hutorendszer ellenorzese
        if coolant >= 105.0:
            cooling_state = 2
            faults.append('P0217 Hutoviz tulmelegedes')
        elif coolant >= 97.0:
            cooling_state = 1
            faults.append('W01 Magas hutoviz homerseklet')
        else:
            cooling_state = 0

        # 2. Turbonyomas ellenorzese (magasabb fordulaton elvart a toltes)
        if rpm > 1400.0 and boost_bar < 0.55:
            turbo_state = 2
            faults.append('P0299 Alacsony turbonyomas')
        elif rpm > 1400.0 and boost_bar < 0.75:
            turbo_state = 1
            faults.append('W02 Gyenge toltesnyomas')
        else:
            turbo_state = 0

        # 3. Toltes / akkumulator feszultseg ellenorzese
        if voltage < 12.0:
            battery_state = 2
            faults.append('P0562 Alacsony toltesfeszultseg')
        elif voltage < 13.3:
            battery_state = 1
            faults.append('W03 Csokkent generator toltes')
        else:
            battery_state = 0

        # Osszesitett jarmuallapot meghatarozasa
        overall_state = max(cooling_state, turbo_state, battery_state)

        # Allapot kodok publikalasa
        status_msg = Int32MultiArray()
        status_msg.data = [overall_state, cooling_state, turbo_state, battery_state]
        self.pub_status.publish(status_msg)

        # Szoveges jelentes osszeallitasa
        text_msg = String()
        if not faults:
            text_msg.data = (
                f'STATUS: OK | RPM: {rpm:.0f} | Temp: {coolant:.1f} C | '
                f'Boost: {boost_bar:.2f} bar | Batt: {voltage:.2f} V'
            )
        else:
            fault_str = ', '.join(faults)
            text_msg.data = (
                f'HIBA ({fault_str}) | RPM: {rpm:.0f} | Temp: {coolant:.1f} C | '
                f'Boost: {boost_bar:.2f} bar | Batt: {voltage:.2f} V'
            )
        self.pub_text.publish(text_msg)

        # Csak allapotvaltozaskor irunk a konzolra, hogy ne szemetelje tele
        if overall_state != self.last_overall:
            if overall_state == 0:
                self.get_logger().info('Rendszer allapot: NORMAL (OK)')
            elif overall_state == 1:
                self.get_logger().warn(f'Figyelmeztetes eszlelve: {text_msg.data}')
            else:
                self.get_logger().error(f'Kritikus hiba eszlelve: {text_msg.data}')
            self.last_overall = overall_state


def main(args=None):
    """Initialize and spin the diagnostic evaluator node."""
    rclpy.init(args=args)
    node = DiagnosticEvaluator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()