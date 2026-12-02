
import math
import time

from communication.ipc import SensorPublisher


MAX_DISTANCE_M = 1.5

DIRECTION_ANGLES = {
    "front": 0,
    "front_right": 45,
    "right": 90,
    "back_right": 135,
    "back": 180,
    "back_left": 225,
    "left": 270,
    "front_left": 315,
}

publisher = SensorPublisher()


def create_snapshot(elapsed):
    # Simulated sensor readings
    readings = {
        "front": 0.6 + 0.3 * math.sin(elapsed),
        "front_right": 1.0,
        "right": 1.2,
        "back_right": None,
        "back": None,
        "back_left": None,
        "left": 1.3,
        "front_left": 0.9,
    }

    # Simulated objects
    objects = []

    for name, angle in DIRECTION_ANGLES.items():
        distance = readings[name]

        if distance is not None and 0 < distance < MAX_DISTANCE_M:
            objects.append({
                "sensor": name,
                "sector": round(angle / 20) % 18,
                "angle": angle,
                "distance": distance,
            })

    # Simulated IMU movement
    heading = (elapsed * 30) % 360

    walking = int(elapsed / 5) % 2 == 0
    speed = 1.2 if walking else 0.0

    imu_data = {
        "heading": heading,
        "walking": walking,
        "speed": speed,
    }

    return {
        "timestamp": time.time(),
        "sensors": readings,
        "objects": objects,
        "imu": imu_data,
    }


try:
    print("Sending simulated dashboard data...")
    print("Press Ctrl+C to stop.")

    start_time = time.monotonic()

    while True:
        elapsed = time.monotonic() - start_time

        snapshot = create_snapshot(elapsed)
        publisher.publish(snapshot)

        imu = snapshot["imu"]

        print(
            f"\rHeading: {imu['heading']:6.1f}° | "
            f"Walking: {imu['walking']} | "
            f"Speed: {imu['speed']:.1f} m/s",
            end="",
            flush=True,
        )

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nStopping test...")

finally:
    publisher.close()
    print("Publisher closed.")
