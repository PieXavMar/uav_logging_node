import csv
import os
from datetime import datetime
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String, Float32
from geometry_msgs.msg import Point, PoseStamped
from nav_msgs.msg import Path

class LoggingNode(Node):
    def __init__(self):
        super().__init__('logging_node')
        #log folder
        self.log_dir = 'logs'
        os.makedirs(self.log_dir, exist_ok=True)

        #timestamped CSV file
        now_str = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.log_file_path = os.path.join(self.log_dir, f'mission_log_{now_str}.csv')

        self.log_file = open(self.log_file_path, mode='w', newline='')
        self.csv_writer = csv.writer(self.log_file)

        #CSV header
        self.csv_writer.writerow([
            'timestamp',
            'event_type',
            'source',
            'details',
            'x',
            'y',
            'z',
            'speed',
            'path_length'
        ])
        self.log_file.flush()

        #subscriptions
        self.create_subscription(Bool, '/uav_start', self.uav_start_callback, 10)
        self.create_subscription(Bool, '/destination_discovery', self.destination_discovery_callback, 10)
        self.create_subscription(String, '/vehicle_comm', self.vehicle_comm_callback, 10)
        self.create_subscription(Point, '/destination_location', self.destination_location_callback, 10)
        self.create_subscription(Bool, '/ugv_start', self.ugv_start_callback, 10)
        self.create_subscription(Point, '/ugv_destination_received', self.ugv_destination_received_callback, 10)
        self.create_subscription(Path, '/ugv_path', self.ugv_path_callback, 10)
        self.create_subscription(Float32, '/ugv_speed', self.ugv_speed_callback, 10)
        self.create_subscription(Bool, '/ugv_end', self.ugv_end_callback, 10)
        self.create_subscription(Bool, '/uav_end', self.uav_end_callback, 10)
        self.get_logger().info(f'Logging Node started. Writing to {self.log_file_path}')

    def write_log(self, event_type, source, details='', x='', y='', z='', speed='', path_length=''):
        timestamp = datetime.now().isoformat()
        self.csv_writer.writerow([
            timestamp,
            event_type,
            source,
            details,
            x,
            y,
            z,
            speed,
            path_length
        ])
        self.log_file.flush()

        self.get_logger().info(
            f'Logged event: {event_type} | source={source} | details={details}'
        )

    def uav_start_callback(self, msg: Bool):
        if msg.data:
            self.write_log(
                event_type='UAV_START',
                source='UAV',
                details='UAV mission started'
            )

    def destination_discovery_callback(self, msg: Bool):
        if msg.data:
            self.write_log(
                event_type='DESTINATION_DISCOVERY',
                source='UAV',
                details='Destination discovered'
            )

    def vehicle_comm_callback(self, msg: String):
        self.write_log(
            event_type='VEHICLE_COMMUNICATION',
            source='UAV_UGV',
            details=msg.data
        )

    def destination_location_callback(self, msg: Point):
        self.write_log(
            event_type='DESTINATION_LOCATION',
            source='UAV',
            details='Destination coordinates identified',
            x=msg.x,
            y=msg.y,
            z=msg.z
        )

    def ugv_start_callback(self, msg: Bool):
        if msg.data:
            self.write_log(
                event_type='UGV_START',
                source='UGV',
                details='UGV mission started'
            )

    def ugv_destination_received_callback(self, msg: Point):
        self.write_log(
            event_type='UGV_DESTINATION_RECEIVED',
            source='UGV',
            details='UGV received destination location',
            x=msg.x,
            y=msg.y,
            z=msg.z
        )

    def ugv_path_callback(self, msg: Path):
        path_len = len(msg.poses)
        self.write_log(
            event_type='UGV_PATH_GENERATED',
            source='UGV',
            details='UGV generated path',
            path_length=path_len
        )

    def ugv_speed_callback(self, msg: Float32):
        self.write_log(
            event_type='UGV_SPEED',
            source='UGV',
            details='UGV current speed',
            speed=msg.data
        )

    def ugv_end_callback(self, msg: Bool):
        if msg.data:
            self.write_log(
                event_type='UGV_END',
                source='UGV',
                details='UGV mission ended'
            )

    def uav_end_callback(self, msg: Bool):
        if msg.data:
            self.write_log(
                event_type='UAV_END',
                source='UAV',
                details='UAV mission ended'
            )

    def destroy_node(self):
        self.get_logger().info('Closing mission log file.')
        if hasattr(self, 'log_file') and not self.log_file.closed:
            self.log_file.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = LoggingNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()