class Camera:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        if not hasattr(self, 'initialized'):  # Bu kontrol sadece ilk defa başlatma için yapılır.
            self.initialized = True
            self.status = "off"

    def turn_on(self):
        self.status = "on"
        print("Camera is now ON")

    def turn_off(self):
        self.status = "off"
        print("Camera is now OFF")

    def get_status(self):
        return self.status