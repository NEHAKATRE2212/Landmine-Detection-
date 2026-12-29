# Landmine Detector Robot (research prototype)
**Never use on a real or suspected minefield.** A rolling robot can trigger mines; this is for lab demos with harmless metal targets.

## Run
    pip install -r requirements.txt
    python app.py                # simulation, http://localhost:5001
    python app.py --pi --camera  # on a Raspberry Pi

## Architecture
Sensors (metal detector, ultrasonic, GPS, GPR) -> Controller (safety rules) -> L298N motors; Flask dashboard over Wi-Fi.

## Status
- Runs in simulation: drive commands, stop on metal or obstacle, link-loss stop, CSV detection log, voice buttons (browser dependent).
- Written but untested on hardware: GPIO motors and sensors, GPS, camera.
- Design only: GPR (simulated score), 360 degree / night-vision mount, autonomous GPS navigation, Bluetooth.

The dashboard has no login: use only on a private network. Test with wheels off the ground first.
Echo pin of HC-SR04 needs a voltage divider. Motors need their own supply with common ground.
