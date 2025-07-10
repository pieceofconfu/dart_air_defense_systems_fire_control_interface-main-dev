from pyzbar.pyzbar import decode
from PIL import Image
import cv2

class ReadQrFromFrame:
      
    def read_qr_from_frame(self, frame):
        pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        qr_codes = decode(pil_img)

        if qr_codes is None:
            print("QR kodu bulunamadı.")
            return None

        for qr in qr_codes:
            data = qr.data.decode('utf-8')
            print(f"QR'den okunan veri: {data}")
            if data in ["A", "B"]:
                return data

        return None