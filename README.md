# Traffic Analytics with OpenCV

Count moving objects crossing a virtual line in stationary-camera traffic footage. The pipeline combines background subtraction, contour filtering, centroid tracking and directional event logging.

## Quick start

Install Python 3.11 or newer, then run these commands from this folder.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe generate_demo.py
.\.venv\Scripts\python.exe app.py demo.mp4 --show --save-video
```

Press Q in the preview window to stop. Results are written to `results/events.csv` and `results/annotated.mp4`. The included generator creates a synthetic demonstration locally.

## Use your own footage

```powershell
.\.venv\Scripts\python.exe app.py "traffic.mp4" --line 0.5 --min-area 800 --show --save-video
```

Use footage you have permission to process. Choose a stationary camera with traffic moving across the vertical counting line. Adjust `--line` (fraction of image width) and `--min-area` (minimum contour area in pixels) to suit the scene. Use `0` as the source for a webcam. Preview and video export are optional. Use `--output folder` to change the results directory. Existing result files in that directory are overwritten.

## How it works

1. MOG2 estimates the background and isolates moving regions.
2. Thresholding and morphology remove some noise and fill gaps.
3. Contours become bounding boxes. A centroid tracker assigns persistent IDs using nearest-distance matching.
4. A track crossing the line is counted once, with direction and timestamp recorded in CSV.

The first 30 frames warm up the background model. The visible count is the number of current tracked regions and can serve as a rough density indicator.

## Limitations

This is motion-based tracking. It does not classify vehicles. Pedestrians, shadows, camera motion, weather and overlapping vehicles can cause errors. IDs can switch when objects overlap. For stronger performance, evaluate against manually labeled footage and consider a trained detector and a motion-aware tracker.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## Résumé description

Built a Python and OpenCV traffic analytics pipeline that tracks moving objects, counts directional line crossings and exports timestamped events and annotated video.
