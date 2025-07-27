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
        self.flip_code = 1  # 1 = yatay (ayna düzeltme)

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

        if self.flip_code is not None:
            frame = cv2.flip(frame, self.flip_code)

        # Mavi-kırmızı dengele
        frame = self._preserve_red_blue_balance(frame)

        # Hafif parlaklık ve kontrast
        frame = cv2.convertScaleAbs(frame, alpha=1.1, beta=10)

        # Yavaş olan filtre yerine hızlı blur kullan
        frame = cv2.GaussianBlur(frame, (3, 3), 0)

        return frame


    def release(self):
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release()

    def set_width_and_height(self, w, h):
        self.frame_width = w
        self.frame_height = h

    def set_device(self, device):
        self.device_index = device

    def set_flip_code(self, flip_code):
        self.flip_code = flip_code

    # 🔵🔴 Sadece mavi ve kırmızı dengesi
    def _preserve_red_blue_balance(self, img):
        result = img.copy()
        b, g, r = cv2.split(result)

        # Sadece kırmızı ve mavi kanallar normalize edilir
        b_avg = np.mean(b)
        r_avg = np.mean(r)

        b_scale = 128 / b_avg if b_avg != 0 else 1
        r_scale = 128 / r_avg if r_avg != 0 else 1

        b = cv2.multiply(b, b_scale)
        r = cv2.multiply(r, r_scale)

        # Klip ve birleştir
        b = np.clip(b, 0, 255).astype(np.uint8)
        r = np.clip(r, 0, 255).astype(np.uint8)

        return cv2.merge([b, g, r])
