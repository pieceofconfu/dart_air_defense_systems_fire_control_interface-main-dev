from abc import ABC, abstractmethod

class IModeService(ABC):
    @abstractmethod
    def set_mode(self, mode: str):
        """Set the operation mode"""
        pass
    
    @abstractmethod
    def get_mode_status(self):
        """Get current mode status"""
        pass 