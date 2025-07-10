from image_processing.base_target_detection import BaseTargetDetection
from ultralytics import YOLO
from model.balloon import Balloon
import statistics
from util.qr_detector import ReadQrFromFrame  # örnek dosya adı

class TargetDetectionStage3(BaseTargetDetection):
    def __init__(self, model_path, region_model_path, shape_model_path):
        self.model = YOLO(model_path)
        self.region_model = YOLO(region_model_path)
        self.shape_model = YOLO(shape_model_path)
        self.qr_detector = ReadQrFromFrame()
        self.rotation_list = []
        self.shape_list = []

    def detect(self, frame):
        """Ana hedefleri tespit eder."""
        results = self.model(frame)
        balloons = []

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                label = self.model.names[int(box.cls[0])]
                balloon = Balloon(-1, -1, -1, -1, -1, label, frame.copy(), x1, x2, y1, y2)
                balloons.append(balloon)

        return balloons

    def detect_shape(self, frame):
        results = self.shape_model(frame)
        for result in results:
            for box in result.boxes:
                label = self.shape_model.names[int(box.cls[0])]
                if label != " ":
                    self.shape_list.append(label)

                if len(self.shape_list) >= 10:
                    mod_shape = statistics.mode(self.shape_list)
                    self.shape_list.clear()
                    return mod_shape
        return ""

        

    def detect_qr(self, frame):
        """QR koddan bölge tespiti yapar"""
        qr_direction = self.qr_detector.read_qr_from_frame(frame)
        # if qr_direction is not " ":
        #     self.rotation_list.append(qr_direction)
        # if len(self.rotation_list) >= 10:
        #     mod_rotation = statistics.mode(self.rotation_list)
        #     self.rotation_list.clear()
        #     print("QR MOD YÖN:", mod_rotation)
        #     self.rotation_list.clear()
            # return mod_rotation
        return qr_direction
