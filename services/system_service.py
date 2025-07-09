from abc import ABC, abstractmethod

class ISystemService(ABC):
    @abstractmethod
    def turn_on(self):
        """Turn on the system"""
        pass
    
    @abstractmethod
    def turn_off(self):
        """Turn off the system"""
        pass
    
    @abstractmethod
    def get_status(self):
        """Get system status"""
        pass 