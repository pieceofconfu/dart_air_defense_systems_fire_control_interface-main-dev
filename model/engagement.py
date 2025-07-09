class Engagement:
    def __init__(self, region: str, shape: str):
        self.region = region
        self.shape = shape

    def __repr__(self):
        return f"Engagement(region='{self.region}', shape='{self.shape}')"

    def to_dict(self):
        return {
            'region': self.region,
            'shape': self.shape
        }

    def update(self, region: str = None, shape: str = None):
        if region is not None:
            self.region = region
        if shape is not None:
            self.shape = shape

    # eksik parametre var mı ?
    def is_it_ok(self):
        if self.region == "" or self.shape == "":
            return False
        return True
    
    def delete(self):
        self.region = ""
        self.shape = ""

    def toString(self):
        return "BÖLGE: " + str(self.region) + " " + " ŞEKİL: " + str(self.shape)