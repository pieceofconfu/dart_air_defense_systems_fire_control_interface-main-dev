from abc import ABC, abstractmethod

class IMainController(ABC):
    @abstractmethod
    def set_target_detection(self, target_detection):
        """Set target detection component"""
        pass
    
    @abstractmethod
    def start_mission(self):
        """Start the mission"""
        pass 