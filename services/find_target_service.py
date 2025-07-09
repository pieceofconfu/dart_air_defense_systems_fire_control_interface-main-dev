from abc import ABC, abstractmethod

class IFindTargetService(ABC):
    @abstractmethod
    def turn_on(self):
        """Turn on target finding"""
        pass
    
    @abstractmethod
    def turn_off(self):
        """Turn off target finding"""
        pass
    
    @abstractmethod
    def get_status(self):
        """Get target finding status"""
        pass 