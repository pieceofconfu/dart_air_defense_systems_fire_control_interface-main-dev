from handler.stage_handler.i_stage_state_handler import IStageStateHandler

class JoystickControlHandler(IStageStateHandler):
    def __init__(self, joystick_service, movement_service, find_target_service):
        self.joystick_service = joystick_service
        self.movement_service = movement_service
        self.find_target_service = find_target_service

    def handle(self, frame):

        if(self.find_target_service.get_status()):
            self.joystick_service.stop()
        else:
            self.joystick_service.start()

        if self.joystick_service._running:
            self.movement_service.move(
                self.joystick_service.get_x(),
                self.joystick_service.get_y()
            )