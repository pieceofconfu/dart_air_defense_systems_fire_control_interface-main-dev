from injector import singleton
from services.main_controller_service import IMainController

@singleton
class MainControllerManager(IMainController):
    def __init__(self):
        self.target_detection = None
    
    def set_target_detection(self, target_detection):
        self.target_detection = target_detection
    
    def start_mission(self):
        print("\n🚀 Görev başlatılıyor...")
        
        if self.target_detection is None:
            print("❌ Hedef tespit sistemi bağlı değil!")
            return
        
        target = self.target_detection.detect_target()
        if target:
            print(f"🎯 Hedef bulundu: {target}")
        else:
            print("🔍 Hedef bulunamadı.") 