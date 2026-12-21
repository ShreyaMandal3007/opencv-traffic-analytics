"""Stationary-camera traffic analytics. Run with --help for options."""
import argparse
import csv
from pathlib import Path
import cv2
from tracker import Tracker


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Video path or camera index, e.g. 0")
    parser.add_argument("--output", default="results", help="Output directory")
    parser.add_argument("--line", type=float, default=0.5, help="Vertical counting line as fraction of frame width")
    parser.add_argument("--min-area", type=int, default=800)
    parser.add_argument("--show", action="store_true", help="Display live preview; press Q to stop")
    parser.add_argument("--save-video", action="store_true")
    args = parser.parse_args()
    if not 0 < args.line < 1 or args.min_area < 1:
        parser.error("--line must be between 0 and 1 and --min-area must be positive")
    cap = cv2.VideoCapture(int(args.source) if args.source.isdigit() else args.source)
    if not cap.isOpened():
        parser.error("Cannot open video source")
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    subtractor = cv2.createBackgroundSubtractorMOG2(history=300, varThreshold=32, detectShadows=True)
    tracker = Tracker()
    counts = {"left_to_right": 0, "right_to_left": 0}
    sides = {}
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    writer = None
    frame_no = 0
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    try:
        with (out / "events.csv").open("w", newline="", encoding="utf-8") as f:
            log = csv.writer(f)
            log.writerow(["frame", "seconds", "track_id", "direction"])
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                frame_no += 1
                height, width = frame.shape[:2]
                line = int(width * args.line)
                mask = subtractor.apply(frame)
                _, mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
                mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                boxes = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) >= args.min_area]
                # Background model needs a short warm-up period.
                tracks = tracker.update(boxes if frame_no > 30 else [])
                for t in tracks:
                    x, y, w, h = t.box
                    cx, cy = t.center
                    side = -1 if cx < line - 5 else 1 if cx > line + 5 else 0
                    previous = sides.get(t.id, 0)
                    if side:
                        if previous and side != previous and not t.counted:
                            direction = "left_to_right" if side == 1 else "right_to_left"
                            counts[direction] += 1
                            t.counted = True
                            log.writerow([frame_no, round(frame_no / fps, 3), t.id, direction])
                        sides[t.id] = side
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (60, 220, 80), 2)
                    cv2.putText(frame, f"ID {t.id}", (x, max(18, y-6)), cv2.FONT_HERSHEY_SIMPLEX, .55, (60, 220, 80), 2)
                sides = {tid: side for tid, side in sides.items() if tid in tracker.tracks}
                cv2.line(frame, (line, 0), (line, height), (0, 200, 255), 2)
                label = f"R: {counts['left_to_right']}  L: {counts['right_to_left']}  Visible: {len(tracks)}"
                cv2.rectangle(frame, (0, 0), (min(width, 460), 38), (25, 25, 25), -1)
                cv2.putText(frame, label, (10, 26), cv2.FONT_HERSHEY_SIMPLEX, .65, (255, 255, 255), 2)
                if args.save_video:
                    if writer is None:
                        writer = cv2.VideoWriter(str(out / "annotated.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
                        if not writer.isOpened():
                            raise RuntimeError("Cannot create annotated video")
                    writer.write(frame)
                if args.show:
                    cv2.imshow("Traffic analytics", frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
        if args.show:
            cv2.destroyAllWindows()
    print(f"Frames: {frame_no} | Counts: {counts} | Results: {out.resolve()}")


if __name__ == "__main__":
    main()
