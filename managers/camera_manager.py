from injector import singleton
from services.camera_service import ICameraService

@singleton
class CameraManager(ICameraService):
    def __init__(self):
        import cv2
        self.initialized = True
        self.status = False
        self.frame_width = 0
        self.frame_height = 0
        #self.cap = cv2.VideoCapture(0)

        self.device_index = None
        self.cap = cv2.VideoCapture(self.device_index, cv2.CAP_V4L2)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 3840)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 2160)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        self.cap.set(cv2.CAP_PROP_FPS, 30)
    
    def _ensure_camera_open(self):
        import cv2
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.device_index, cv2.CAP_V4L2)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 3840)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 2160)
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
    def get_frame(self):
        self._ensure_camera_open()
        ret, frame = self.cap.read()
        return frame if ret else None
    
    def release(self):
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release() 

    def set_width_and_height(self, w, h):
        self.frame_width = w
        self.frame_height = h

    def set_device(self, device):
        self.device_index = device