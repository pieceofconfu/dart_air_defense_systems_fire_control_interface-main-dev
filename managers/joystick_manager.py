import serial
import threading
import time
from injector import singleton
from services.joystick_service import IJoystickService

@singleton
class JoystickManager(IJoystickService):
    def __init__(self, port, baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.ser = None
        self._thread = None
        self._running = False
        self._x = 0
        self._y = 0
        self._button_pressed = False

    def start(self):
        if not self._running:
            try:
                self.ser = serial.Serial(self.port, self.baudrate, timeout=1)
                time.sleep(2)
                self._running = True
                self._thread = threading.Thread(target=self._read_data)
                self._thread.daemon = True
                self._thread.start()
            except serial.SerialException as e:
                print("Serial port error:", e)

    def stop(self):
        self._running = False
        if self.ser and self.ser.is_open:
            self.ser.close()

    def _read_data(self):
        while self._running:
            try:
                line = self.ser.readline().decode('utf-8').strip()
                if line:
                    x_str, y_str, btn_str = line.split("\t")
                    self._x = int(x_str.split(":")[1].strip())
                    self._y = int(y_str.split(":")[1].strip())
                    self._button_pressed = btn_str.split(":")[1].strip()
            except ValueError as e:
                print(e)
                continue
            except serial.SerialException as e:
                print("Serial port read error:", e)
                break

    def get_x(self):
        return self._x

    def get_y(self):
        return self._y

    def is_button_pressed(self):
        return self._button_pressed 