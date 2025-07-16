from image_processing.base_target_detection import BaseTargetDetection
from ultralytics import YOLO
from model.balloon import Balloon
from util.qr_detector import QrDetector

class TargetDetectionStage3(BaseTargetDetection):
    def __init__(self, model_path, region_model_path, shape_model_path, qr_model_path):
        self.model = YOLO(model_path)
        self.region_model = YOLO(region_model_path)
        self.shape_model = YOLO(shape_model_path)
        self.qr_model = YOLO(qr_model_path)
        self.qr_detector = QrDetector()

    def detect(self, frame):
        """Kamera görüntüsünden tüm hedefleri tespit eder ve takibe alır."""
        results = self.model(frame)

        balloons = []
        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                label = self.model.names[int(box.cls[0].tolist())]

                balloon = Balloon(-1, -1, -1, -1, -1, label, frame.copy(), x1, x2, y1, y2)
                balloons.append(balloon)

        return balloons

    def detect_region(self, frame):
        """Kamera görüntüsünden tüm hedefleri tespit eder ve takibe alır."""

        results = self.region_model(frame)

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                label = self.region_model.names[int(box.cls[0].tolist())]

                return label
        
        return ""
    
    def detect_region_with_qr(self, frame):
        qr_direction = self.qr_detector.detect(frame)
        if qr_direction:
            print("QR bulundu:", qr_direction)
            return qr_direction
        
        return ""

    def detect_shape(self, frame):
        """Kamera görüntüsünden tüm hedefleri tespit eder ve takibe alır."""
        results = self.shape_model(frame)

        if results and results[0].boxes and len(results[0].boxes) > 0:
            box = results[0].boxes[0]
            class_id = int(box.cls[0].tolist())
            return self.shape_model.names[class_id]

        # for result in results:
        #     for box in result.boxes:
        #         x1, y1, x2, y2 = box.xyxy[0].tolist()
        #         label = self.shape_model.names[int(box.cls[0].tolist())]

        #         return label
            
        return ""