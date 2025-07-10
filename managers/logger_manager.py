from injector import singleton
from services.logger_service import ILoggerService

@singleton
class LoggerManager(ILoggerService):
    def __init__(self):
        self._log_box = None
        self.last_log = None
    
    def add_log(self, text: str):
        if self._log_box is not None:
            if text != self.last_log:
                self._log_box.append(text)
                self.last_log = text
    
    def set_log_box(self, log_box):
        self._log_box = log_box 