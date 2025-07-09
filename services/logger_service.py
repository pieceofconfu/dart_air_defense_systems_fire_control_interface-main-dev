from abc import ABC, abstractmethod

class ILoggerService(ABC):
    @abstractmethod
    def add_log(self, text: str):
        """Add a log message"""
        pass
    
    @abstractmethod
    def set_log_box(self, log_box):
        """Set the log box widget"""
        pass 