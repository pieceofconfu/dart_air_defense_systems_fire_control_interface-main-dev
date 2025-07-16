from handler.stage_handler.i_stage_state_handler import IStageStateHandler

class EngagementCheckHandler(IStageStateHandler):
    def __init__(self, stage3_instance):
        self.stage = stage3_instance  # reference to Stage3 instance

    def handle(self, frame):
        if not self.stage.rules_of_engagement.is_it_ok():
            self.stage.logger_service.add_log("Angajman aranıyor..")
            self.stage.rules_of_engagement = self.stage.get_engagement(frame)

            if not self.stage.rules_of_engagement.is_it_ok():
                return False

            self.stage.ui_updater.update_target_sought_image(
                f"media/{self.stage.rules_of_engagement.shape}.png"
            )

            if self.stage.show_message():
                self.stage.logger_service.add_log("Angajman ONAYLANDI: " + str(self.stage.rules_of_engagement.toString()))
                self.stage.movement_service.move_to_region(region=self.stage.rules_of_engagement.region)
                self.stage.ui_updater.update_engagement_label(self.stage.rules_of_engagement)

            else:
                self.stage.rules_of_engagement.delete()
                self.stage.ui_updater.update_target_sought_image("media/dart_logo.png")
                return False
        return True