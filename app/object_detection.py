
import cv2
import json
from pathlib import Path
from ultralytics import YOLO


def detect_objects():

    # Project directories
    root = Path(__file__).resolve().parent.parent

    input_dir = root / "data" / "frames"
    output_dir = root / "data" / "output" / "annotated_frames"
    report_dir = root / "data" / "processed"

    output_dir.mkdir(parents=True, exist_ok=True)

    # Load lightweight pretrained YOLO model
    print("Loading YOLO model...")

    model = YOLO("yolo11n.pt")

    frame_files = sorted(input_dir.glob("*.jpg"))

    if not frame_files:
        raise FileNotFoundError("No extracted frames found!")

    all_detections = []
    total_objects = 0

    print(f"Processing {len(frame_files)} frames...")

    for frame_path in frame_files:

        frame = cv2.imread(str(frame_path))

        if frame is None:
            continue

        # Run object detection on CPU
        results = model.predict(
            source=frame,
            conf=0.25,
            imgsz=640,
            device="cpu",
            verbose=False
        )

        result = results[0]

        frame_detections = []

        for box in result.boxes:

            class_id = int(box.cls[0])
            confidence = float(box.conf[0])

            x1, y1, x2, y2 = (
                box.xyxy[0].tolist()
            )

            class_name = result.names[class_id]

            detection = {
                "class": class_name,
                "confidence": round(confidence, 3),
                "bounding_box": {
                    "x1": round(x1, 2),
                    "y1": round(y1, 2),
                    "x2": round(x2, 2),
                    "y2": round(y2, 2)
                }
            }

            frame_detections.append(detection)
            total_objects += 1

        # Draw bounding boxes and labels
        annotated_frame = result.plot()

        output_path = output_dir / frame_path.name

        cv2.imwrite(
            str(output_path),
            annotated_frame
        )

        all_detections.append({
            "frame": frame_path.name,
            "objects_detected": len(frame_detections),
            "detections": frame_detections
        })

        print(
            f"{frame_path.name}: "
            f"{len(frame_detections)} objects"
        )

    # Save detection report
    report = {
        "model": "YOLO11n",
        "confidence_threshold": 0.25,
        "frames_processed": len(all_detections),
        "total_objects_detected": total_objects,
        "results": all_detections
    }

    report_path = report_dir / "detection_results.json"

    with open(report_path, "w") as file:
        json.dump(report, file, indent=4)

    print("\nDetection completed!")
    print("Frames processed:", len(all_detections))
    print("Total detections:", total_objects)
    print("Report saved:", report_path)
    print("Annotated images saved:", output_dir)


if __name__ == "__main__":
    detect_objects()
