from injector import singleton
from services.stage_factory_service import IStageFactory

@singleton
class StageFactoryManager(IStageFactory):
    def __init__(self):
        self.stage_classes = {
            "stage0": None,  # Will be set when needed
            "stage1": None,
            "stage2": None,
            "stage3": None
        }
    
    def create_stage(self, stage_name: str):
        from di.di_container import get_injector
        
        # Import stage classes when needed
        if stage_name == "stage0":
            from stages.stage0 import Stage0
            stage_class = Stage0
        elif stage_name == "stage1":
            from stages.stage1 import Stage1
            stage_class = Stage1
        elif stage_name == "stage2":
            from stages.stage2 import Stage2
            stage_class = Stage2
        elif stage_name == "stage3":
            from stages.stage3 import Stage3
            stage_class = Stage3
        else:
            raise ValueError("Invalid stage name")
        
        injector = get_injector()
        return injector.get(stage_class) 