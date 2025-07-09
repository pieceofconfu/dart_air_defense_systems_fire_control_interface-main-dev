from abc import ABC, abstractmethod

class BaseTargetDetection(ABC):
    @abstractmethod
    def detect(self, frame):
        pass 