from stages.base_stage import BaseStage
from stages.restricted_area import IRestrictedArea

class Stage3(BaseStage, IRestrictedArea):

    def update_ui(self, ui_class):
        print("base stage 3 running..")

        ui_class.define_the_boundaries_group_box.hide()

    def target_detection(self):
        pass

    # yasaklı bölge
    def restricted_area(self):
        pass


# kalman
# atış
