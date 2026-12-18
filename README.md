# dart_air_defense_systems_fire_control_interface-main-dev

Refactored **Dependency-Injection (`injector`)** PyQt5 fire-control interface and embedded Arduino firmware for the **DART (Dumlupınar Ar-Ge Takımı)** Air Defense Systems project. Extends the fire-control stack with per-stage YOLOv8 models, `pyzbar` QR engagement decoding, **TFmini LiDAR** distance telemetry over ROS 1, configurable firing/turning restricted zones, serial joystick control, and **MCP2515 CAN Bus / AS5600** closed-loop stepper controllers.

---

## System Architecture

```mermaid
flowchart LR
    DI["di/di_container.py (injector DIModule)"] --> UI["PyQt5 FireControl (view/fire_control.py)"]
    CAM["Camera (/dev/video2 or 0)"] --> UI
    LIDAR["TFmini LiDAR (/tfmini_ros_node/TFmini)"] --> UI
    JOY["Serial Joystick (/dev/ttyACM0)"] --> HAND["Handlers (Stage / TargetDetection / Joystick / Engagement)"]
    UI --> STG["Stages (Stage0..Stage3) + UI Updaters"]
    STG --> DET["Per-Stage YOLOv8 + SORT + Kalman + QR Detector"]
    STG --> ROS["ROS 1 Publisher (x_pos_topic, y_pos_topic, shot_topic)"]
    ROS --> ARD["Arduino ROS-CAN Bridge (new_x_y_ros.ino - 125 kbps)"]
    ARD -->|"CAN 0x123 / 0x122"| STEP["AS5600 Closed-Loop Stepper Nodes (kadar_daha_don_x/y.ino)"]
```

---

## Repository Structure

| Path | Responsibility |
| :--- | :--- |
| `di/di_container.py` | Singleton `injector` DI container binding all service interfaces, manager implementations, joystick port (`JOYSTICK_PORT`), and per-stage YOLOv8 detectors (`best.pt`, `region.pt`, `new_shape.pt`, `qr.pt`). |
| `view/main.py`, `view/fire_control.py`, `view/select_stage.py` | PyQt5 fire-control GUI (`ui/fire_control.ui`) with live crosshair overlay, camera selector (`Varsayılan` / `Logitech`), real-time X/Y angle & TFmini meter readouts, restricted-zone boundary inputs, engagement reset, and log output. |
| `services/` & `managers/` | Clean interface/implementation pairs for `Camera`, `System`, `FindTarget`, `Mode`, `Logger`, `StageFactory`, `MainController`, `Joystick`, `Movement`, `Fire`, and `Publisher`. |
| `handler/` | Modular handlers for stage state transitions (`stage_handler/`), target detection (`target_detection_handler/`), serial joystick control (`joystick_control_handler.py`), and engagement verification (`engagement_check_handler.py`). |
| `image_processing/` | Base detector plus dedicated `TargetDetectionStage0`–`TargetDetectionStage3` pipelines. |
| `stages/` & `ui_updaters/` | Stage 0–3 mission logic decoupled from stage-specific PyQt widget updates. |
| `util/` | `ros_node.py` (`/tfmini_ros_node/TFmini`), `qr_detector.py` (`pyzbar` reading `"A"`/`"B"`), `kalman_filter.py`, `sort.py`, `target_scoring_system.py`, `calculation_size_distance.py`, `comm_class.py`, and `constants.py`. |
| `model/` & `mod_system/` | `Balloon` / `Engagement` data models and `ModeTypes` definitions. |
| `arduino_codes/new_x_y_ros/new_x_y_ros.ino` | Arduino ROS–CAN bridge (`rosserial` + `MCP2515` at `125 kbps`) forwarding `x_pos_topic`/`y_pos_topic` onto CAN IDs `0x123` and `0x122` and publishing physical button state (`D3`) to `button_data`. |
| `kadar_daha_don_x.ino` & `kadar_daha_don_y.ino` | Closed-loop Arduino stepper motor controllers using an **AS5600** I2C magnetic encoder (`0x36`, multi-turn angle tracking) and MCP2515 CAN Bus receiver (`dirPin=D8`, `stepPin=D9`, `CS=D10`) with dynamic step delay and manual serial test commands (`999`/`998`). |
| `media/` & `ui/` | Target shape/color indicator icons (`kırmızı/mavi/yeşil daire/kare/üçgen`, `no_lazer.png`, `dart_logo.png`) and Qt Designer `.ui` files. |

---

## Requirements

### Host PC (Ubuntu / ROS 1)
- **ROS 1** (`rospy`, `std_msgs`, `sensor_msgs`, `rosserial_python`, and optional TFmini ROS driver publishing `/tfmini_ros_node/TFmini`)
- **Python 3.8+** packages:
  - `PyQt5`, `injector`
  - `opencv-python`, `ultralytics`, `numpy`, `Pillow`, `pyzbar`
  - `pyserial`, `filterpy` / `scipy`
- Trained YOLOv8 weights placed under `yolo_models/` (`best.pt`, `region.pt`, `new_shape.pt`, `qr.pt`)

### Arduino Side
- `rosserial_arduino` (`ros.h`, `std_msgs/Int32.h`)
- `autowp/arduino-mcp2515` (`mcp2515.h`), `SPI.h`, and `Wire.h` (for AS5600 I2C encoder sketches)

---

## Setup & Running

1. Verify `JOYSTICK_PORT` in `util/constants.py` (default `/dev/ttyACM0`) and camera mapping in `view/fire_control.py` (`0` / `/dev/video2`).
2. Start ROS Master and `rosserial`:
   ```bash
   roscore
   rosrun rosserial_python serial_node.py _port:=/dev/ttyUSB0 _baud:=115200
   ```
3. Launch the fire-control application:
   ```bash
   python3 -m view.main
   ```
