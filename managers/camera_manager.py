from injector import singleton
from services.camera_service import ICameraService

@singleton
class CameraManager(ICameraService):
    def __init__(self):
        import cv2
        self.initialized = True
        self.status = False
        self.cap = cv2.VideoCapture(0)
    
    def _ensure_camera_open(self):
        import cv2
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(0)
    
    def get_frame(self):
        self._ensure_camera_open()
        ret, frame = self.cap.read()
        return frame if ret else None
    
    def release(self):
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release() 