from stages.base_stage import BaseStage

class Stage0(BaseStage):

    def update_ui(self, ui_class):
        print("base stage 0 running..")
        
        ui_class.sought_group_box.hide()
        

    def target_detection(self):
        pass

# ui
# kilit (system classı)
# konsol girdisi
# atış
# kalman
