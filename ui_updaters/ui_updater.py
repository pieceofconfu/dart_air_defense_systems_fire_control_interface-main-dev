from abc import ABC, abstractmethod

class IUiUpdater(ABC):
    @abstractmethod
    def update_ui(self, ui_class):
        pass 