# zone-counter

Counts people entering a zone on video. YOLOv8 for detection, ByteTrack for tracking.

![demo](docs/demo.gif)

<sub>Demo video: `people-detection.mp4` from [intel-iot-devkit/sample-videos](https://github.com/intel-iot-devkit/sample-videos), CC BY 4.0.</sub>

## Run

```
uv sync
uv run zone-counter video.mp4
```

Webcam: `uv run zone-counter 0`. Press `q` to quit.

On screen: green boxes are tracked people, yellow lines are the paths of box centers (last 30 frames), the blue polygon is the zone.

Sample video (the default zone is set for it):

```
wget -O video.mp4 https://github.com/intel-iot-devkit/sample-videos/raw/master/people-detection.mp4
```

Zone coordinates are in `ZONE` in `src/zone_counter/main.py`.

## Known issues

- tracker id switches can cause double counts
- people already inside the zone on their first frame are not counted
