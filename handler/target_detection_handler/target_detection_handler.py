from abc import ABC, abstractmethod

class ITargetDetectionHandler(ABC):
    @abstractmethod
    def handle(self, frame):
        pass

    def add_to_target_list(self, new_balloon):
        self.temp_target_baloon_list.append(new_balloon)
        for balloon in self.target_baloon_list:
            if balloon.locked_id == new_balloon.locked_id:
                #balloon = new_balloon
                self.target_baloon_list.remove(balloon)
                self.target_baloon_list.append(new_balloon)
                return
        self.target_baloon_list.append(new_balloon)

    def center_empty(self, baloon, frame):
        frame_height, frame_width = frame.shape[:2]
        frame_center_x = frame_width // 2
        frame_center_y = frame_height // 2
        self.frame_center_x = frame_center_x
        self.frame_center_y = frame_center_y

        # Frame'in merkezi balonun sınırları içinde mi?
        if baloon.x1 <= frame_center_x <= baloon.x2 and baloon.y1 <= frame_center_y <= baloon.y2:
            return True
        else:
            return False

