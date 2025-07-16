from stages.base_stage import BaseStage

class Stage1(BaseStage):

    def update_ui(self, ui_class):
        print("base stage 1 running..")
        
        ui_class.define_the_boundaries_group_box.hide()
        ui_class.sought_group_box.hide()
        

    def target_detection(self):
        pass

# ui
# kilit (system classı)
# konsol girdisi
# atış
# kalman
