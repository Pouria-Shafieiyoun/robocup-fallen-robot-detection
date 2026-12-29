# RoboCup: Fallen Robot Detection

Detects other robots in the camera image of a Booster humanoid robot and tells
whether they are lying on the ground (`fallen`) or upright (`standing`).

Built during a RoboCup lab course at Johannes Gutenberg University Mainz. The
course is a group project. This repository contains the data collection and the
training of the detector.

## Example results

| | | |
|---|---|---|
| ![Standing robot, front](docs/standing_front.jpg) | ![Standing robot, side](docs/standing_side.jpg) | ![Fallen robot](docs/fallen_far.jpg) |
| ![Two fallen robots](docs/fallen_two_robots.jpg) | ![Fallen robot with spread arms and legs](docs/fallen_arms_out.jpg) | ![Fallen robot close to the camera](docs/fallen_close.jpg) |

The number on each box is the confidence of the model. The images are cropped.

The confidence varies a lot between poses and distances (0.35 to 0.88 here), and
the model can miss a robot that is only partly visible at the image edge. More
training images of such cases are needed.

## Status

- [x] Record camera images with a ROS 2 node
- [x] Label images and build the dataset
- [x] Fine-tune YOLOv8n on the two classes
- [ ] ROS 2 detector node in C++ (camera image in, detections out)
- [ ] ROS 2 node that publishes status and position of the detected robots

## How it works

```mermaid
graph LR
    A[ROS 2 bag] --> B[camera_recorder]
    B --> C[Label in LabelMe]
    C --> D[json_to_yolo.py]
    D --> E[split_dataset.py]
    E --> F[build_dataset.py]
    F --> G[train.py]
    G --> H[evaluate.py]
```

The camera data was recorded as ROS 2 bags on the robot. `camera_recorder`
subscribes to the head camera, converts the NV12 frames to BGR and saves every
n-th frame. The images were then copied to a laptop for labelling and training.

## Design decisions

- **Small model, two classes.** YOLOv8n is the smallest YOLOv8 model. The robot
  software of the lab already supports YOLO models through ONNX and TensorRT,
  which should make the later integration easier.
- **Split by time, not at random.** Neighbouring frames are almost identical. A
  random split would put near copies of training images into the test set.
- **Axis-aligned boxes.** Rotated boxes would fit a lying robot better, but take
  more labelling effort. They are a possible next step.

## Limitations

Training and test images come from the same recordings, so the measured
accuracy is likely optimistic. A fair test needs separate recordings.

## Usage

### Record images

Requires ROS 2. Copy `ros2/camera_recorder` into the `src` folder of a
workspace, then:

```bash
colcon build --packages-select camera_recorder
source install/setup.bash
ros2 run camera_recorder camera_recorder --ros-args -p save_every_n:=20 -p max_images:=30
```

Play the bag in a second terminal with `ros2 bag play <bag>`.

| Parameter | Default | Description |
|---|---|---|
| `color_topic` | `/boostercamera/head/rgb` | Camera topic (NV12 images) |
| `save_every_n` | `20` | Save every n-th frame |
| `max_images` | `30` | Stop saving after this many images |
| `out_dir` | `~/camera_recorder` | Output folder |

### Train

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd training
```

Put the images and their LabelMe `.json` files into
`training/data/images_raw/<bag_name>/`, then:

```bash
python json_to_yolo.py <bag_name>    # once per bag
python split_dataset.py              # 70 % train, 15 % val, 15 % test
python build_dataset.py
python train.py
python evaluate.py runs/train/weights/best.pt
```

The training images are not part of this repository.

## License

AGPL-3.0, because the project uses
[Ultralytics YOLO](https://github.com/ultralytics/ultralytics).
