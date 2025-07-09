from abc import ABC, abstractmethod

class IStageStateHandler(ABC):
    @abstractmethod
    def handle(self, frame):
        pass