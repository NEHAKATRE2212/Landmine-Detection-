from hardware import Sim
from robot import Controller

class Fake(Sim):
    m, d = False, 100
    def metal(self): return self.m
    def distance_cm(self): return self.d

def make(tmp_path): return Controller(Fake(), log=tmp_path / "log.csv")

def test_metal_stops_and_blocks_forward(tmp_path):
    c = make(tmp_path); c.command("forward"); c.hw.m = True
    assert c.step()["command"] == "stop"
    assert not c.command("forward") and c.command("backward")

def test_obstacle(tmp_path):
    c = make(tmp_path); c.command("go forward"); c.hw.d = 10
    assert c.step()["command"] == "stop"

def test_link_timeout(tmp_path):
    c = make(tmp_path); c.command("forward"); c.last -= 5
    assert c.step()["command"] == "stop"
