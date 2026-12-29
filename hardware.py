"""Two interchangeable backends: Sim (any computer) and Pi (real GPIO)."""
import random

class Sim:
    def __init__(self, seed=1):
        self.rng = random.Random(seed); self.lat, self.lon = 21.1458, 79.0882; self.state = "stop"
    def drive(self, cmd):
        self.state = cmd
        if cmd == "forward": self.lat += 0.000002
        if cmd == "backward": self.lat -= 0.000002
    def metal(self): return self.rng.random() < 0.08
    def gpr(self): return round(self.rng.random(), 2)  # simulated anomaly score
    def distance_cm(self): return self.rng.uniform(10, 200)
    def gps(self): return (self.lat, self.lon)

class Pi:
    """BCM pins. L298N: 17,27 (left), 23,24 (right). Metal detector: 5. HC-SR04: echo 6, trig 13."""
    def __init__(self, port="/dev/serial0"):
        from gpiozero import Robot, DigitalInputDevice, DistanceSensor
        import serial
        self.robot = Robot(left=(17, 27), right=(23, 24))
        self.detector = DigitalInputDevice(5)
        self.sonar = DistanceSensor(echo=6, trigger=13, max_distance=2)  # divide echo to 3.3 V
        self.serial = serial.Serial(port, 9600, timeout=0.2); self.fix = None
    def drive(self, cmd):
        {"forward": lambda: self.robot.forward(0.3), "backward": lambda: self.robot.backward(0.3),
         "left": lambda: self.robot.left(0.3), "right": lambda: self.robot.right(0.3),
         "stop": self.robot.stop}[cmd]()
    def metal(self): return bool(self.detector.value)
    def gpr(self): return None  # no GPR module integrated: proposed design only
    def distance_cm(self): return self.sonar.distance * 100
    def gps(self):
        import pynmea2
        for _ in range(10):
            line = self.serial.readline().decode("ascii", "ignore").strip()
            if line[3:6] == "GGA":
                try:
                    m = pynmea2.parse(line)
                    self.fix = (m.latitude, m.longitude) if m.gps_qual else None
                except pynmea2.ParseError: pass
                break
        return self.fix
