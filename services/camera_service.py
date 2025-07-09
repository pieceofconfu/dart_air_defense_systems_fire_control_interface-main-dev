from abc import ABC, abstractmethod

class ICameraService(ABC):
    @abstractmethod
    def get_frame(self):
        """Get a frame from the camera"""
        pass
    
    @abstractmethod
    def release(self):
        """Release the camera resources"""
        pass 