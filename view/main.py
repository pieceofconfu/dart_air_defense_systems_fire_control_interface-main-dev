import sys
import os
from PyQt5.QtCore import QtMsgType, qInstallMessageHandler
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def suppress_qt_warnings(msg_type, context, message):

    if "Unknown property" in message:
        return

    print(f"{message}")

qInstallMessageHandler(suppress_qt_warnings)

from PyQt5.QtWidgets import QApplication
from di.di_container import get_injector
from view.fire_control import FireControl

def main():
    app = QApplication(sys.argv)
    
    injector = get_injector()
    main_window = injector.get(FireControl)
    
    main_window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()