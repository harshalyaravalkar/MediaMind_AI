
import cv2
import json
import subprocess
import argparse

from pathlib import Path


def get_video_metadata(video_path):

    command = [
        "ffprobe",
        "-v", "error",
        "-show_entries",
        "format=duration,size:"
        "stream=codec_type,codec_name,width,height,"
        "r_frame_rate,sample_rate,channels",
        "-of", "json",
        str(video_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    metadata = json.loads(result.stdout)

    return metadata


def extract_frames(video_path, output_dir, interval=2):

    output_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))

    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)

    if fps <= 0 or frame_count <= 0:
        cap.release()
        raise ValueError("Unable to read video properties")

    duration = frame_count / fps

    timestamps = []
    current_time = 0

    while current_time < duration:

        cap.set(
            cv2.CAP_PROP_POS_MSEC,
            current_time * 1000
        )

        success, frame = cap.read()

        if not success:
            break

        height, width = frame.shape[:2]

        # Reduce frame width to 640 pixels
        if width > 640:

            new_height = int(height * 640 / width)

            frame = cv2.resize(
                frame,
                (640, new_height)
            )

        filename = (
            f"frame_{current_time:07.2f}s.jpg"
        )

        output_path = output_dir / filename

        cv2.imwrite(str(output_path), frame)

        timestamps.append({
            "timestamp": current_time,
            "file": filename
        })

        current_time += interval

    cap.release()

    return timestamps


def detect_scenes(frame_dir, threshold=0.55):

    frame_files = sorted(frame_dir.glob("*.jpg"))

    scenes = []

    previous_histogram = None

    for frame_file in frame_files:

        frame = cv2.imread(str(frame_file))

        if frame is None:
            continue

        histogram = cv2.calcHist(
            [frame],
            [0, 1, 2],
            None,
            [8, 8, 8],
            [0, 256, 0, 256, 0, 256]
        )

        cv2.normalize(
            histogram,
            histogram
        )

        if previous_histogram is not None:

            similarity = cv2.compareHist(
                previous_histogram,
                histogram,
                cv2.HISTCMP_CORREL
            )

            if similarity < threshold:

                timestamp = (
                    frame_file.stem
                    .replace("frame_", "")
                    .replace("s", "")
                )

                scenes.append({
                    "timestamp": float(timestamp),
                    "similarity": round(
                        float(similarity), 3
                    )
                })

        previous_histogram = histogram

    return scenes


def create_video_clip(
    video_path,
    output_path,
    start=0,
    duration=15
):

    command = [
        "ffmpeg",
        "-y",
        "-ss", str(start),
        "-i", str(video_path),
        "-t", str(duration),
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "28",
        "-c:a", "aac",
        str(output_path)
    ]

    subprocess.run(
        command,
        check=True
    )

    print("Video clip created:", output_path)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("video")

    parser.add_argument(
        "--interval",
        type=int,
        default=2
    )

    parser.add_argument(
        "--clip-start",
        type=int,
        default=0
    )

    parser.add_argument(
        "--clip-duration",
        type=int,
        default=15
    )

    args = parser.parse_args()

    video_path = Path(args.video)

    if not video_path.exists():
        raise FileNotFoundError(video_path)

    project_dir = Path(__file__).resolve().parent.parent

    frames_dir = project_dir / "data" / "frames"
    output_dir = project_dir / "data" / "output"
    processed_dir = project_dir / "data" / "processed"

    output_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    print("\n1. Extracting video metadata...")

    metadata = get_video_metadata(video_path)

    with open(
        processed_dir / "metadata.json",
        "w"
    ) as file:

        json.dump(metadata, file, indent=4)

    print(json.dumps(metadata, indent=4))

    print("\n2. Extracting video frames...")

    frames = extract_frames(
        video_path,
        frames_dir,
        args.interval
    )

    print("Frames extracted:", len(frames))

    print("\n3. Detecting possible scene changes...")

    scenes = detect_scenes(frames_dir)

    with open(
        processed_dir / "scenes.json",
        "w"
    ) as file:

        json.dump(scenes, file, indent=4)

    print("Possible scene changes:", len(scenes))

    print("\n4. Generating video clip...")

    create_video_clip(
        video_path,
        output_dir / "preview_clip.mp4",
        args.clip_start,
        args.clip_duration
    )

    print("\nProcessing completed successfully!")


if __name__ == "__main__":
    main()
