from PyQt5 import QtCore, QtGui, QtWidgets, uic
import sys

def main():
    from select_stage import SelectStage

    app = QtWidgets.QApplication(sys.argv)
    window = SelectStage()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()