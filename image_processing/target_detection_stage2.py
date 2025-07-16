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

    def detect(self, frame):
        """Kamera görüntüsünden tüm hedefleri tespit eder ve takibe alır."""
        results = self.model(frame)
        detected_objects = []

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                confidence = box.conf[0].tolist()
                label = self.model.names[int(box.cls[0].tolist())]
                detected_objects.append([x1, y1, x2, y2, confidence])

                
        if len(detected_objects) > 0:
            tracked_objects = self.tracker.update(np.array(detected_objects))
        else:
            tracked_objects = self.tracker.update(np.empty((0, 5)))

        balloons = []
        for obj in tracked_objects:
            x1, y1, x2, y2, track_id = obj
            track_id = int(track_id)

            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2
            measurement = np.array([[center_x], [center_y]])

            # Eğer bu ID için daha önce bir Kalman filtresi oluşturulmamışsa oluştur
            if track_id not in self.kalman_filters:
                self.kalman_filters[track_id] = KalmanFilter()

            kalman = self.kalman_filters[track_id]

            # Kalman filtresini güncelle ve geleceği tahmin et
            estimated_position = kalman.update(measurement)
            future_position = kalman.predict_future()

            pred_x, pred_y = int(estimated_position[0, 0]), int(estimated_position[1, 0])
            future_x, future_y = int(future_position[0, 0]), int(future_position[1, 0])

            # Görselleştirme (isteğe bağlı)
            cv2.circle(frame, (pred_x, pred_y), 5, (0, 0, 255), -1)
            cv2.circle(frame, (future_x, future_y), 5, (255, 0, 0), -1)

            print(f"🟢 ID {track_id} | Kalman: x={pred_x:.2f}, y={pred_y:.2f} | Gelecek: x={future_x:.2f}, y={future_y:.2f}")

            label = self.model.names[int(result.boxes.cls[0].tolist())]

            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (255, 0, 0), 2)

            # Yazıyı dikdörtgenin üstüne yerleştir
            cv2.putText(frame, label, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX,
                        0.9, (255, 0, 0), 2)
            
            cv2.circle(frame, (int((x1+x2)/2), int((y1+y2)/2)), 5, (255, 0, 0), -1)

            # Balloon nesnesi oluştur
            if label == "Dusman":
                balloon = Balloon(track_id, future_x, future_y, pred_x, pred_y, label, frame.copy(), x1, x2, y1, y2)
                balloons.append(balloon)

        return balloons