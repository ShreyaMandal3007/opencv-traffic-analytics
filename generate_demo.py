"""Create a deterministic synthetic traffic video for a first run."""
import cv2
import numpy as np


def main():
    width, height = 800, 440
    writer = cv2.VideoWriter("demo.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 25, (width, height))
    if not writer.isOpened():
        raise RuntimeError("Cannot create demo.mp4")
    rng = np.random.default_rng(42)
    road = np.full((height, width, 3), 55, dtype=np.uint8)
    noise = rng.integers(0, 15, (height, width, 1), dtype=np.uint8)
    road = cv2.add(road, np.repeat(noise, 3, axis=2))
    for y in (70, 220, 370):
        for x in range(0, width, 70):
            cv2.line(road, (x, y), (x+35, y), (155, 155, 155), 3)
    try:
        for frame_no in range(300):
            frame = road.copy()
            if frame_no > 35:
                for start in (36, 85, 140, 195):
                    age = frame_no - start
                    if 0 <= age < 100:
                        x = -90 + age * 10
                        cv2.rectangle(frame, (x, 120), (x+82, 164), (60, 130, 225), -1)
                        cv2.rectangle(frame, (x+17, 126), (x+55, 145), (190, 205, 215), -1)
                    if 0 <= age < 100:
                        x = width - age * 10
                        cv2.rectangle(frame, (x, 275), (x+82, 319), (210, 160, 60), -1)
                        cv2.rectangle(frame, (x+20, 281), (x+58, 300), (190, 205, 215), -1)
            writer.write(frame)
    finally:
        writer.release()
    print("Created demo.mp4")


if __name__ == "__main__":
    main()
