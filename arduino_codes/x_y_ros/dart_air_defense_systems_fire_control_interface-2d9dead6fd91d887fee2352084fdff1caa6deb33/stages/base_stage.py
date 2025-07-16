from abc import ABC, abstractmethod

class BaseStage(ABC):
    @abstractmethod
    def update_ui(self, ui_class):
        print("base stage running..")

    @abstractmethod
    def target_detection(self):
        pass