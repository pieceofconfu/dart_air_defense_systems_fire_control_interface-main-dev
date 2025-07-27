from util.calculation_size_distance import CalculationSizeDistance
from util.target_scoring_system import TargetScoringSystem

calculation_size_distance = CalculationSizeDistance()
target_scoring_system = TargetScoringSystem()

class Balloon:
    def __init__(self, locked_id, future_x, future_y, pred_x, pred_y, detected_label, detected_frame, x1, x2, y1, y2):
        # Sınıfın özellikleri
        self.future_x = future_x
        self.future_y = future_y
        self.pred_x = pred_x
        self.pred_y = pred_y
        self.detected_label = detected_label
        self.detected_frame = detected_frame
        self.locked_id = locked_id
        self.x1 = x1
        self.x2 = x2
        self.y1 = y1
        self.y2 = y2

    def __repr__(self):
        # Nesnenin metin temsili
        return f"PredictionPacket(locked_id={self.locked_id}, future_x={self.future_x}, future_y={self.future_y}, " \
               f"pred_x={self.pred_x}, pred_y={self.pred_y}, " \
               f"detected_label={self.detected_label}, detected_frame={self.detected_frame})"

    def update_coordinates(self, future_x=None, future_y=None, pred_x=None, pred_y=None):
        """Koordinatları güncelleyen metot."""
        if future_x is not None:
            self.future_x = future_x
        if future_y is not None:
            self.future_y = future_y
        if pred_x is not None:
            self.pred_x = pred_x
        if pred_y is not None:
            self.pred_y = pred_y

    def update_detection_info(self, detected_label=None, detected_frame=None):
        """Tespit edilen etiket ve frame bilgilerini güncelleyen metot."""
        if detected_label is not None:
            self.detected_label = detected_label
        if detected_frame is not None:
            self.detected_frame = detected_frame

    def __str__(self):
        return f"{self.locked_id} balloon"
    
    def score(self):

        distance = calculation_size_distance.calculate_distance_from_box_future(self.future_x, self.future_y)
        size = calculation_size_distance.calculate_size_from_box_future(self.future_x, self.future_y)
        
        if size is not None and distance is not None:
            total_score = target_scoring_system.calculate_total_score(size, distance)
        else:
            total_score = 0

        return total_score
    
    def get_center_x(self):
        return (self.x1 + self.x2) / 2

    def get_center_y(self):
        return (self.y1 + self.y2) / 2
    
    # def get_degree_x(self):
    #     # return int(((self.x1 + self.x2)/8.5)+177) % 360
    #     """Balonun ekranın ortasına göre yatay (X) açı farkını derece olarak verir."""
    #     screen_width = 1541
    #     fov_x = 90.0  # Kamera yatay açısı
    #     screen_center_x = screen_width / 2

    #     balon_merkezi_x = (self.x1 + self.x2) / 2
    #     piksel_diff_x = balon_merkezi_x - screen_center_x  # Sağ pozitif, sol negatif

    #     distance_x = (piksel_diff_x / screen_width) * fov_x
    #     return round(distance_x)
    
    def get_degree_x(self):
        screen_width = 1541
        fov_x = 90.0  # Kamera yatay açısı
        screen_center_x = screen_width / 2

        balon_merkezi_x = (self.x1 + self.x2) / 2
        piksel_diff_x = balon_merkezi_x - screen_center_x

        # Katsayı ile hassaslık azaltılıyor
        scale_factor_x = 0.5
        distance_x = (piksel_diff_x / screen_width) * fov_x * scale_factor_x
        
        # HATA PAYI EKLENDİ
        tolerance = 0.05
        if abs(distance_x) <= tolerance:
            return 0

        return int(distance_x * 1000)
    # Sağ pozitif, sol negatif olacak şekilde tersleniyor



    # def get_degree_y(self):
    #     # return int(68-(int((self.y1+self.y2)/2)-455.5)*(60/911))
    #     """Balonun ekranın ortasına göre dikey (Y) açı farkını derece olarak verir."""
    #     screen_height = 911
    #     fov_y = 60.0  # Kamera dikey açısı
    #     screen_center_y = screen_height / 2

    #     balon_merkezi_y = (self.y1 + self.y2) / 2
    #     piksel_diff_y = screen_center_y- balon_merkezi_y  # Yukarı pozitif, aşağı negatif

    #     distance_y = int((piksel_diff_y / screen_height) * fov_y)
    #     return round(distance_y)
            
    def get_degree_y(self):
        screen_height = 911
        fov_y = 60.0  # Kamera dikey açısı
        screen_center_y = screen_height / 2

        balon_merkezi_y = (self.y1 + self.y2) / 2
        piksel_diff_y = screen_center_y - balon_merkezi_y

        # Katsayı ile hassaslık azaltılıyor (daha yumuşak)
        scale_factor_y = 0.5  # Daha düşük = daha yavaş ve yumuşak hareket
        distance_y = (piksel_diff_y / screen_height) * fov_y * scale_factor_y
        degree_y = (distance_y)

        # HATA PAYI EKLENDİ
        tolerance = 0.05  # Derece toleransı düşürüldü
        if abs(degree_y) <= tolerance:
            return 0
        return int(degree_y*-1000)
