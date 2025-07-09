from injector import singleton
from services.mode_service import IModeService

@singleton
class ModeManager(IModeService):
    def __init__(self):
        from mod_system.mode_types import ModeTypes
        self.current_mode = ModeTypes.MANUAL
    
    def set_mode(self, mode: str):
        from mod_system.mode_types import ModeTypes
        if mode == ModeTypes.MANUAL:
            self.current_mode = ModeTypes.MANUAL
        elif mode == ModeTypes.AUTONOMOUS:
            self.current_mode = ModeTypes.AUTONOMOUS
        else:
            raise ValueError("Geçersiz mod! Manuel veya Otonom seçilmeli.")
    
    def get_mode_status(self):
        return self.current_mode 