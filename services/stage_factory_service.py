from abc import ABC, abstractmethod

class IStageFactory(ABC):
    @abstractmethod
    def create_stage(self, stage_name: str):
        """Create a stage instance"""
        pass 