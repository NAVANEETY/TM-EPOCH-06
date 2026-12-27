import rclpy
from rclpy.node import Node

class JointControllerNode(Node):
    def __init__(self):
        super().__init__("joint_controller_node")
        self.get_logger().info("TM-EPOCH-06 Joint Controller started")

def main(args=None):
    rclpy.init(args=args)
    node = JointControllerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main