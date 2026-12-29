import os
from datetime import datetime

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Image


class CameraRecorder(Node):
    """Save every n-th frame of the robot's head camera as PNG."""

    def __init__(self):
        super().__init__('camera_recorder')

        self.declare_parameter('color_topic', '/boostercamera/head/rgb')
        topic = self.get_parameter('color_topic').value

        self.declare_parameter('save_every_n', 20)
        self.declare_parameter('max_images', 30)
        self.declare_parameter('out_dir', os.path.expanduser('~/camera_recorder'))
        self.save_every_n = self.get_parameter('save_every_n').value
        self.max_images = self.get_parameter('max_images').value

        # one folder per start, so runs do not overwrite each other
        run = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.out_dir = os.path.join(self.get_parameter('out_dir').value, run)
        os.makedirs(self.out_dir, exist_ok=True)

        self.frame_count = 0
        self.saved_count = 0

        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,  # a smaller queue loses frames during bag playback
        )

        self.subscription = self.create_subscription(
            Image, topic, self.callback_image, qos)
        self.get_logger().info(
            f'Subscribed to {topic}, saving every {self.save_every_n}th frame '
            f'(max {self.max_images}) to {self.out_dir}')

    def callback_image(self, msg: Image):
        # check format and size
        if msg.encoding != 'nv12':
            self.get_logger().error(f'Unexpected encoding: {msg.encoding}',
                                    throttle_duration_sec=5.0)
            return
        expected = msg.width * msg.height * 3 // 2
        if len(msg.data) != expected:
            self.get_logger().error(
                f'Data length {len(msg.data)} != expected {expected}',
                throttle_duration_sec=5.0)
            return

        # NV12 layout: Y plane on top, interleaved UV plane below
        yuv = np.frombuffer(msg.data, dtype=np.uint8).reshape(
            msg.height * 3 // 2, msg.width)

        # NV12 -> BGR (height x width x 3)
        bgr = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_NV12)

        # save every n-th frame until max_images is reached
        self.frame_count += 1
        if (self.saved_count < self.max_images
                and (self.frame_count - 1) % self.save_every_n == 0):
            path = os.path.join(self.out_dir, f'img_{self.saved_count:04d}.png')
            cv2.imwrite(path, bgr)
            self.saved_count += 1
            self.get_logger().info(
                f'Saved {self.saved_count}/{self.max_images}: {path}')

        stamp = msg.header.stamp
        self.get_logger().info(
            f'{msg.width}x{msg.height}, bgr shape={bgr.shape}, '
            f'stamp={stamp.sec}.{stamp.nanosec:09d}',
            throttle_duration_sec=1.0)


def main(args=None):
    rclpy.init(args=args)
    node = CameraRecorder()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()  # no error if already shut down


if __name__ == '__main__':
    main()
