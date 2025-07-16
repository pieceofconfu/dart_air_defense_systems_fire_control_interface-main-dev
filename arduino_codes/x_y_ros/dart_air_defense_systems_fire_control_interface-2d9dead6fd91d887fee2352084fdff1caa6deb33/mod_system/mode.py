from .singleton import SingletonMeta
from mod_system.mode_types import ModeTypes

class AutonomousMode:
    def __init__(self):
        self.status = ModeTypes.AUTONOMOUS
    
    def get_status(self):
        return self.status
    
class ManualMod:
    def __init__(self):
        self.status = ModeTypes.MANUAL
    
    def get_status(self):
        return self.status

class Mode(metaclass=SingletonMeta):

    def __init__(self):
        self.manuel = ManualMod()
        self.otonom = AutonomousMode()
        self.current_mode = self.manuel
        print()

    def set_mode(self, mode: str):
        if mode == ModeTypes.MANUAL:
            self.current_mode = self.manuel
        elif mode == ModeTypes.AUTONOMOUS:
            self.current_mode = self.otonom
        else:
            raise ValueError("Geçersiz mod! Manuel veya Otonom seçilmeli.")
    
    def get_mode_status(self):
        return self.current_mode.get_status()
