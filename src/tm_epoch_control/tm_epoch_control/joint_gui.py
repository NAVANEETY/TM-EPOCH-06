import tkinter as tk
from tkinter import ttk
import math
import threading

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.executors import MultiThreadedExecutor

from sensor_msgs.msg import JointState
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration

class ROSController(Node):
    def __init__(self):
        super().__init__("joint_gui_controller")
        self.joint_names = ["Joint1", "Joint2", "Joint3","Joint4", "Joint5", "Joint6"]
        self.current_positions = {}
        self.action_client = ActionClient(self,FollowJointTrajectory,
                                          '/joint_trajectory_controller/follow_joint_trajectory')
        self.subscription = self.create_subscription(JointState,"/joint_states",self.joint_state_callback,10)
    def joint_state_callback(self,msg):
        for name, position in zip(msg.name, msg.position):
            if name in self.joint_names:
                self.current_positions[name] = position
    def move_joint(self,joint_name,angle_degrees):
        if not self.action_client.server_is_ready():
            self.get_logger().error("Trajectory action server unavailable")
            return
        if len(self.current_positions) != 6:
            self.get_logger().error("Waiting for all joint states")
            return
        target = self.current_positions.copy()
        target[joint_name] = math.radians(angle_degrees)
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joint_names
        point = JointTrajectoryPoint()
        point.positions = []
        for name in self.joint_names:
            point.positions.append(target[name])
        point.time_from_start = Duration(sec=3, nanosec=0)
        goal.trajectory.points.append(point)
        self.action_client.send_goal_async(goal)


class JointGUI :
    def __init__(self,root):
        self.root = root
        self.ros_controller = ROSController()
        self.root.title("Joint Controller")
        self.root.geometry("450x350")
        self.joints  = ["Joint1", "Joint2", "Joint3","Joint4", "Joint5", "Joint6"]

        ttk.Label(root,text="Select Joint").pack(pady=10)
        self.joint_box = ttk.Combobox(root,values=self.joints,state="readonly")
        self.joint_box.current(0)
        self.joint_box.pack()

        ttk.Label(root, text="Target Angle (degrees)").pack(pady=10)
        self.angle_slider = tk.Scale(root,from_=-135,to=135,orient="horizontal",length=350,command=self.slider_changed)
        self.angle_slider.pack()

        self.angle_entry = ttk.Entry(root)
        self.angle_entry.insert(0, "0")
        self.angle_entry.pack(pady=10)

        ttk.Button(root,text="MOVE JOINT",command=self.move_joint).pack(pady=15)

    def slider_changed(self, value):
        self.angle_entry.delete(0, tk.END)
        self.angle_entry.insert(0, str(int(float(value))))

    def move_joint(self):
        try:
            angle = float(self.angle_entry.get())
            joint = self.joint_box.get()
            if not joint:
                return
            if (angle>135 or angle<-135):
                self.ros_controller.get_logger().error("Angle exceeds Limit")
                return
            self.ros_controller.move_joint(joint,angle)
        except ValueError:
            print("Enter a valid numerical angle")

def main():
    rclpy.init()
    root = tk.Tk()
    app = JointGUI(root)
    executor = MultiThreadedExecutor()
    executor.add_node(app.ros_controller)
    ros_thread = threading.Thread(
        target=executor.spin,
        daemon=True
    )
    ros_thread.start()
    root.mainloop()
    executor.shutdown()
    app.ros_controller.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
