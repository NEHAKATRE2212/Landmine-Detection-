import csv, threading, time
from datetime import datetime

COMMANDS = {"forward", "backward", "left", "right", "stop"}

class Controller:
    def __init__(self, hw, log="detections.csv", timeout=2.0):
        self.hw, self.log, self.timeout = hw, log, timeout
        self.cmd, self.last, self.alert = "stop", time.monotonic(), ""
        self.blocked = False; self.lock = threading.RLock()

    def command(self, text):
        words = text.lower().split()
        cmd = "stop" if "stop" in words else next((w for w in words if w in COMMANDS), None)
        if cmd is None: return False
        with self.lock:
            # after a detection, only reversing out is allowed
            if self.blocked and cmd not in ("stop", "backward"): return False
            if cmd == "backward": self.blocked = False
            self.cmd, self.last = cmd, time.monotonic()
        return True

    def step(self):
        with self.lock:
            metal, score, dist = self.hw.metal(), self.hw.gpr(), self.hw.distance_cm()
            if time.monotonic() - self.last > self.timeout: self.cmd = "stop"  # lost link
            if metal and self.cmd != "backward":
                if not self.blocked: self.record(score)
                self.blocked, self.cmd, self.alert = True, "stop", "Metal detected: stopped"
            elif self.cmd == "forward" and dist < 30:
                self.cmd, self.alert = "stop", "Obstacle ahead: stopped"
            elif not self.blocked: self.alert = ""
            self.hw.drive(self.cmd)
            return {"command": self.cmd, "alert": self.alert, "metal": metal,
                    "gpr": score, "distance_cm": round(dist), "gps": self.hw.gps()}

    def record(self, score):
        pos = self.hw.gps() or ("", "")
        with open(self.log, "a", newline="") as f:
            csv.writer(f).writerow([datetime.now().isoformat(timespec="seconds"), *pos, score])
