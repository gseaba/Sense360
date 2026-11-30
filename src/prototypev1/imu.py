
import math

from adafruit_bno08x.i2c import BNO08X_I2C
from adafruit_bno08x import BNO_REPORT_ROTATION_VECTOR


class IMU:
    def __init__(self, i2c, address=0x4B):
        """
        Initialize the BNO085 using an existing I2C bus.
        """
        self.bno = BNO08X_I2C(i2c, address=address)
        self.bno.enable_feature(BNO_REPORT_ROTATION_VECTOR)

    def get_heading(self):
        """
        Return heading in degrees (0-360).
        Returns None if a valid reading is unavailable.
        """
        try:
            qi, qj, qk, qr = self.bno.quaternion

            siny_cosp = 2.0 * (qr * qk + qi * qj)
            cosy_cosp = 1.0 - 2.0 * (qj * qj + qk * qk)

            yaw_rad = math.atan2(siny_cosp, cosy_cosp)
            yaw_deg = math.degrees(yaw_rad)

            return yaw_deg % 360.0

        except (RuntimeError, OSError, ValueError, TypeError, IndexError):
            return None
