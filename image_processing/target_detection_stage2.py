from image_processing.base_target_detection import BaseTargetDetection
from ultralytics import YOLO
import cv2
from util.sort import Sort
import numpy as np
from util.kalman_filter import KalmanFilter
from model.balloon import Balloon

class TargetDetectionStage2(BaseTargetDetection):
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)
        self.tracker = Sort()
        self.kalman_filters = {}

    def create_kalman_filter(self):
        kf = cv2.KalmanFilter(4, 2)  # 4 durum: x, y, dx, dy — 2 ölçüm: x, y
        kf.measurementMatrix = np.array([[1, 0, 0, 0],
                                         [0, 1, 0, 0]], np.float32)
        kf.transitionMatrix = np.array([[1, 0, 1, 0],
                                        [0, 1, 0, 1],
                                        [0, 0, 1, 0],
                                        [0, 0, 0, 1]], np.float32)
        kf.processNoiseCov = np.eye(4, dtype=np.float32) * 0.03
        kf.measurementNoiseCov = np.eye(2, dtype=np.float32) * 0.5
        return kf

    def detect(self, frame):
        results = self.model(frame)
        detected_objects = []

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                confidence = box.conf[0].tolist()
                label = self.model.names[int(box.cls[0].tolist())]

                if label == "Dusman":
                    detected_objects.append([x1, y1, x2, y2, confidence])
                    cv2.putText(frame, label, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX,
                        0.9, (255, 0, 0), 2)
                else:
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (255, 0, 0), 2)
                    cv2.putText(frame, label, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX,
                        0.9, (255, 0, 0), 2)

        tracked_objects = self.tracker.update(np.array(detected_objects)) if detected_objects else self.tracker.update(np.empty((0, 5)))
        
        balloons = []
        for obj in tracked_objects:
            x1, y1, x2, y2, track_id = obj
            track_id = int(track_id)

            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2
            measurement = np.array([[np.float32(center_x)], [np.float32(center_y)]])

            if track_id not in self.kalman_filters:
                self.kalman_filters[track_id] = self.create_kalman_filter()
                #self.kalman_filters[track_id].statePre = np.array([[center_x], [center_y], [0], [0]], dtype=np.float32)
                frame_height, frame_width = frame.shape[:2]
                center_frame_x = frame_width / 2
                center_frame_y = frame_height / 2
                self.kalman_filters[track_id].statePre = np.array([[center_frame_x], [center_frame_y], [0], [0]], dtype=np.float32)

            kf = self.kalman_filters[track_id]
            predicted = kf.predict()
            estimated = kf.correct(measurement)

            pred_x, pred_y = int(estimated[0]), int(estimated[1])
            future_x, future_y = int(predicted[0]), int(predicted[1])

            cv2.circle(frame, (pred_x, pred_y), 5, (0, 0, 255), -1)
            cv2.circle(frame, (future_x, future_y), 5, (255, 0, 0), -1)

            print(f"🟢 ID {track_id} | Kalman: x={pred_x:.2f}, y={pred_y:.2f} | Gelecek: x={future_x:.2f}, y={future_y:.2f}")

            balloon = Balloon(track_id, future_x, future_y, pred_x, pred_y, label, frame.copy(), x1, x2, y1, y2)
            balloons.append(balloon)

        return balloons