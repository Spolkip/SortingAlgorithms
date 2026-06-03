import random
try:
    from PIL import Image
except ImportError:
    pass

class Pixel:
    def __init__(self, r, g, b, original_index):
        self.r = r
        self.g = g
        self.b = b
        self.original_index = original_index
        # Calculate perceived luminance for sorting
        self.brightness = 0.299 * r + 0.587 * g + 0.114 * b
        
    def __lt__(self, other):
        if type(other) in (int, float): return self.brightness < other
        return self.brightness < other.brightness
        
    def __le__(self, other):
        if type(other) in (int, float): return self.brightness <= other
        return self.brightness <= other.brightness
        
    def __gt__(self, other):
        if type(other) in (int, float): return self.brightness > other
        return self.brightness > other.brightness
        
    def __ge__(self, other):
        if type(other) in (int, float): return self.brightness >= other
        return self.brightness >= other.brightness
        
    def __eq__(self, other):
        if type(other) in (int, float): return self.brightness == other
        return self.brightness == other.brightness

    def __sub__(self, other):
        if type(other) in (int, float): return self.brightness - other
        return self.brightness - other.brightness

    def __rsub__(self, other):
        if type(other) in (int, float): return other - self.brightness
        return other - self.brightness

    def __add__(self, other):
        if type(other) in (int, float): return self.brightness + other
        return self.brightness + other.brightness

    def __radd__(self, other):
        if type(other) in (int, float): return other + self.brightness
        return other + self.brightness

    def __truediv__(self, other):
        if type(other) in (int, float): return self.brightness / other
        return self.brightness / other.brightness

    def __floordiv__(self, other):
        if type(other) in (int, float): return self.brightness // other
        return self.brightness // other.brightness

    def __int__(self):
        return int(self.brightness)

    def __float__(self):
        return float(self.brightness)

def load_image(filepath, size=64):
    """Loads an image, resizes it to size x size, and returns a 1D list of Pixels."""
    try:
        img = Image.open(filepath).convert('RGB')
        # If size is given as an int, make it square. Or preserve aspect ratio? Square is easier to map to 1D.
        img = img.resize((size, size))
        pixels = list(img.getdata())
        pixel_objs = []
        for i, p in enumerate(pixels):
            pixel_objs.append(Pixel(p[0], p[1], p[2], i))
        return pixel_objs, size
    except Exception as e:
        return None, str(e)

def scramble_pixels(pixels):
    random.shuffle(pixels)
    return pixels
