from injector import singleton
from services.camera_service import ICameraService
import cv2
import numpy as np

@singleton
class CameraManager(ICameraService):
    def __init__(self):
        self.initialized = True
        self.status = False
        self.frame_width = 0
        self.frame_height = 0

        self.device_index = None
        self.cap = cv2.VideoCapture(self.device_index, cv2.CAP_V4L2)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        self.cap.set(cv2.CAP_PROP_FPS, 30)
    
    def _ensure_camera_open(self):
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.device_index, cv2.CAP_V4L2)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
    def get_frame(self):
        self._ensure_camera_open()
        ret, frame = self.cap.read()
        if not ret:
            return None

        # Yatay olarak çevir (ayna etkisini kaldırmak için)
        frame = cv2.flip(frame, 1)

        # === Renk Filtreleme ve Parlaklık Ayarı ===
        # Normalizasyon
        normalized = cv2.normalize(frame, None, 0, 255, cv2.NORM_MINMAX)
        b, g, r = cv2.split(normalized)

        # Renk kanallarını çarpanlarla ayarla
        g = cv2.multiply(g, 1.2)
        r = cv2.multiply(r, 2.5)
        b = cv2.multiply(b, 2.3)

        # 0-255 aralığına sabitle ve uint8'e dönüştür
        r = np.clip(r, 0, 255).astype(np.uint8)
        g = np.clip(g, 0, 255).astype(np.uint8)
        b = np.clip(b, 0, 255).astype(np.uint8)

        # Kanalları birleştir
        restored = cv2.merge([b, g, r])

        # Parlaklık artır (alpha: kontrast, beta: parlaklık)
        brighter = cv2.convertScaleAbs(restored, alpha=1.0, beta=30)

        return brighter

    
    def release(self):
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release() 

    def set_width_and_height(self, w, h):
        self.frame_width = w
        self.frame_height = h

    def set_device(self, device):
        self.device_index = device
