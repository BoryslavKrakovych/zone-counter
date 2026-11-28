import sys
from collections import defaultdict, deque

import cv2
import numpy as np
from ultralytics import YOLO

# zone polygon (x, y), change it for your video
# default: far part of the floor in the sample people-detection.mp4 (768x432)
ZONE = np.array([[20, 215], [740, 215], [740, 320], [20, 320]], np.int32)

TRAIL_LEN = 30  # how many past box centers to draw per track


class ZoneCounter:
    def __init__(self, model_path="yolo26n.pt", zone=ZONE):
        self.model = YOLO(model_path)
        self.zone = zone
        self.prev = {}  # track id -> was inside on previous frame
        self.counted = set()
        self.trails = defaultdict(lambda: deque(maxlen=TRAIL_LEN))  # track id -> box centers

    def update(self, frame):
        """Track people on one frame, update the count and draw on the frame."""
        # class 0 = person
        res = self.model.track(frame, persist=True, classes=[0], verbose=False)[0]

        if res.boxes.id is not None:
            for box, tid in zip(res.boxes.xyxy.tolist(), res.boxes.id.int().tolist()):
                x1, y1, x2, y2 = map(int, box)
                foot = ((x1 + x2) // 2, y2)  # bottom center, used for the zone test
                now_in = cv2.pointPolygonTest(self.zone, (float(foot[0]), float(foot[1])), False) >= 0

                # count when a person goes from outside to inside
                if now_in and self.prev.get(tid) is False:
                    self.counted.add(tid)
                self.prev[tid] = now_in

                trail = self.trails[tid]
                trail.append(((x1 + x2) // 2, (y1 + y2) // 2))  # box center
                if len(trail) > 1:
                    cv2.polylines(frame, [np.array(trail, np.int32)], False, (0, 255, 255), 3)

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        cv2.polylines(frame, [self.zone], True, (255, 0, 0), 2)
        cv2.putText(frame, f"count: {len(self.counted)}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        return frame


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else 0
    if isinstance(source, str) and source.isdigit():
        source = int(source)  # webcam index

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        sys.exit(f"Cannot open video source: {source}")

    counter = ZoneCounter()

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        cv2.imshow("zone-counter", counter.update(frame))
        if cv2.waitKey(1) == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("total:", len(counter.counted))


if __name__ == "__main__":
    main()
