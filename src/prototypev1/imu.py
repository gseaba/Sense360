import math
import time

from adafruit_extended_bus import ExtendedI2C
from adafruit_bno08x.i2c import BNO08X_I2C
from adafruit_bno08x import (
    BNO_REPORT_ROTATION_VECTOR,
    BNO_REPORT_ACCELEROMETER,
)


class IMU:
    def __init__(self, bus=8, address=0x4B):
        # Initialize the BNO085 on its dedicated I2C bus
        self.i2c = ExtendedI2C(bus)
        self.bno = BNO08X_I2C(self.i2c, address=address)

        # Enable required sensor reports
        self.bno.enable_feature(BNO_REPORT_ROTATION_VECTOR)
        self.bno.enable_feature(BNO_REPORT_ACCELEROMETER)

        self.walking = False
        self.speed = 0.0

        self.motion_threshold = 1.2
        self.last_motion_time = 0.0

    def read(self):
        try:
            # Read orientation quaternion
            qi, qj, qk, qr = self.bno.quaternion

            # Calculate heading
            siny = 2.0 * (qr * qk + qi * qj)
            cosy = 1.0 - 2.0 * (qj * qj + qk * qk)

            heading = math.degrees(math.atan2(siny, cosy)) % 360.0

            # Read acceleration (m/s^2)
            ax, ay, az = self.bno.acceleration

            # Calculate acceleration magnitude
            magnitude = math.sqrt(ax**2 + ay**2 + az**2)

            # Detect movement based on deviation from gravity
            now = time.monotonic()

            if abs(magnitude - 9.81) > self.motion_threshold:
                self.last_motion_time = now

            self.walking = (now - self.last_motion_time) < 0.5

            # Temporary walking speed estimate
            self.speed = 1.2 if self.walking else 0.0

            return {
                "heading": heading,
                "walking": self.walking,
                "speed": self.speed,
            }

        except (RuntimeError, OSError, ValueError, TypeError, IndexError):
            return None

    def cleanup(self):
        self.i2c.deinit()
