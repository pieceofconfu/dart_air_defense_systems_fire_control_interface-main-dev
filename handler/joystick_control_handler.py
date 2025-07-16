from handler.stage_handler.i_stage_state_handler import IStageStateHandler
from services.fire_service import IFireService

class JoystickControlHandler(IStageStateHandler):
    def __init__(self, joystick_service, movement_service, find_target_service, fire_service: IFireService):
        self.joystick_service = joystick_service
        self.movement_service = movement_service
        self.find_target_service = find_target_service
        self.fire_service = fire_service

        self.prev_fire_button_state = False  # önceki buton durumu

    def handle(self):
        if(self.find_target_service.get_status()):
            #self.joystick_service.stop()
            self.movement_service.stop_joystick_movement()
        else:
            self.movement_service.start_joystick_movement()
            self.joystick_service.start()

        if self.joystick_service._running:
            self.movement_service.move(
                self.joystick_service.get_x(),
                self.joystick_service.get_y()
            )

    def handle_fire(self):
        if(self.joystick_service.is_button_pressed() == "false"):
            self.fire_service.fire_on()
        else:
            self.fire_service.fire_off()