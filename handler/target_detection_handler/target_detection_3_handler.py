from handler.stage_handler.i_stage_state_handler import IStageStateHandler

class TargetDetection3Handler(IStageStateHandler):
    def __init__(self, stage3_instance, logger_service, movement_service):
        self.stage = stage3_instance
        self.temp_target_baloon_list = []
        self.target_baloon_list = []
        self.logger_service = logger_service
        self.movement_service = movement_service

    def handle(self, frame):
        self.stage.main_controller_service.set_target_detection(self.stage.target_detection)

        balloons = self.stage.target_detection.detect(frame)
        for balloon in balloons:
            if balloon.locked_id is not None:
                self.stage.add_to_target_list(balloon)
                print(f"{len(self.stage.target_baloon_list)} balon tespit edildi.")

        if balloons:
            self.stage.ui_updater.update_target_sought_image("media/dart_logo.png")
            self.stage.find_target_service.turn_off()
            self.stage.rules_of_engagement.delete()
            self.stage.joystick_service.start()