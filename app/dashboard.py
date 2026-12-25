
import streamlit as st
import subprocess
import json
import sys
import shutil
import hashlib

from pathlib import Path

# -------------------------------------------------
# PROJECT CONFIGURATION
# -------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

INPUT_DIR = ROOT / "data" / "input"
OUTPUT_DIR = ROOT / "data" / "output"
PROCESSED_DIR = ROOT / "data" / "processed"
FRAMES_DIR = ROOT / "data" / "frames"

VIDEO_PATH = INPUT_DIR / "sample.mp4"

for folder in [INPUT_DIR, OUTPUT_DIR, PROCESSED_DIR, FRAMES_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="MediaMind AI",
    page_icon="🎬",
    layout="wide"
)

# -------------------------------------------------
# CUSTOM CSS
# -------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0e1117;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #f0f2f6;
}

[data-testid="stSidebar"] {
    background-color: #191919;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 2rem;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 12px;
}

[data-testid="stSidebar"] label {
    font-size: 15px;
}

.metric-card {
    background-color: #1b2332;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #303c50;
}

.status-text {
    color: #9baec9;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------

def run_script(script_name, arguments=None):

    script_path = ROOT / "app" / script_name

    command = [
        sys.executable,
        str(script_path)
    ]

    if arguments:
        command.extend(arguments)

    result = subprocess.run(
        command,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr or result.stdout
        )

    return result.stdout

def load_json(filename):

    path = PROCESSED_DIR / filename

    if not path.exists():
        return None

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

def clear_directory(directory):

    directory.mkdir(parents=True, exist_ok=True)

    for item in directory.iterdir():

        if item.is_dir():
            shutil.rmtree(item)

        else:
            item.unlink()

def create_subtitled_video():

    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg:
        raise RuntimeError(
            "FFmpeg was not found. Check that FFmpeg is installed "
            "and added to your Windows PATH."
        )

    subtitle_file = OUTPUT_DIR / "subtitles.srt"
    output_video = OUTPUT_DIR / "subtitled_video.mp4"

    if not subtitle_file.exists():
        raise RuntimeError("Subtitle file was not generated.")

    # If no speech was detected, retain the original video.
    if subtitle_file.stat().st_size == 0:
        shutil.copy2(VIDEO_PATH, output_video)
        return False

    
    subtitle_filter = (
        "subtitles=subtitles.srt:"
        "force_style='FontName=Arial,"
        "FontSize=26,"
        "Bold=1,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,"
        "BackColour=&H80000000,"
        "BorderStyle=1,"
        "Outline=3,"
        "Shadow=2,"
        "Alignment=2,"
        "MarginV=45'"
    )


    command = [
        ffmpeg,
        "-y",
        "-i", str(VIDEO_PATH),
        "-vf", subtitle_filter,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        str(output_video)
    ]

    result = subprocess.run(
        command,
        cwd=str(OUTPUT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr or "Subtitle rendering failed."
        )

    return True

def format_timestamp(seconds):

    minutes = int(seconds // 60)
    remaining_seconds = seconds % 60

    return f"{minutes:02d}:{remaining_seconds:05.2f}"

# -------------------------------------------------
# SESSION STATE
# -------------------------------------------------

if "video_uploaded" not in st.session_state:
    st.session_state.video_uploaded = False

if "analysis_complete" not in st.session_state:
    st.session_state.analysis_complete = False

if "processing_logs" not in st.session_state:
    st.session_state.processing_logs = []

if "video_hash" not in st.session_state:
    st.session_state.video_hash = None

if "subtitles_rendered" not in st.session_state:
    st.session_state.subtitles_rendered = False

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

with st.sidebar:

    st.title("🎬 MediaMind AI")

    st.caption("AI Video Intelligence Platform")

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Video Analysis",
            "Transcription",
            "Highlight Studio",
            "Export Center"
        ],
        label_visibility="collapsed"
    )

# -------------------------------------------------
# DASHBOARD
# -------------------------------------------------

if page == "Dashboard":

    st.title("Media Intelligence Dashboard")

    st.caption(
        "Analyse, understand and transform video content using AI."
    )

    uploaded_file = st.file_uploader(
        "Upload your video",
        type=["mp4", "mov", "mkv"]
    )

    if uploaded_file:

        video_bytes = uploaded_file.getvalue()

        current_hash = hashlib.sha256(video_bytes).hexdigest()

        if current_hash != st.session_state.video_hash:

            # Remove outputs from the previous video.
            clear_directory(OUTPUT_DIR)
            clear_directory(PROCESSED_DIR)
            clear_directory(FRAMES_DIR)

            with open(VIDEO_PATH, "wb") as file:
                file.write(video_bytes)

            st.session_state.video_hash = current_hash
            st.session_state.video_uploaded = True
            st.session_state.analysis_complete = False
            st.session_state.subtitles_rendered = False

        st.success("Video uploaded successfully!")

        st.video(str(VIDEO_PATH))

        st.info(
            f"File: {uploaded_file.name} | "
            f"Size: {uploaded_file.size / (1024 * 1024):.2f} MB"
        )

    if st.session_state.video_uploaded:

        st.divider()

        st.subheader("Processing Pipeline")

        if st.button(
            "🚀 Analyse Video",
            type="primary",
            use_container_width=True
        ):

            stages = [
                (
                    "Video Processing",
                    "video_processing.py",
                    [
                        str(VIDEO_PATH),
                        "--interval", "2",
                        "--clip-start", "0",
                        "--clip-duration", "15"
                    ]
                ),
                (
                    "Object Detection",
                    "object_detection.py",
                    None
                ),
                (
                    "Audio Intelligence",
                    "audio_processing.py",
                    None
                )
            ]

            progress = st.progress(0)

            log_area = st.container()

            try:

                for index, (name, script, args) in enumerate(stages):

                    with log_area:

                        st.write(f"⏳ Running {name}...")

                        output = run_script(script, args)

                        with st.expander(
                            f"{name} – Execution logs"
                        ):
                            st.code(output)

                    progress.progress(
                        (index + 1) / len(stages)
                    )

                st.write("⏳ Rendering synchronized subtitles...")

                subtitles_created = create_subtitled_video()

                st.session_state.subtitles_rendered = subtitles_created
                st.session_state.analysis_complete = True

                st.success(
                    "Video analysis completed successfully!"
                )

                if subtitles_created:
                    st.success("Subtitles rendered into the video.")

                else:
                    st.info(
                        "No speech subtitles were available. "
                        "The original video was retained."
                    )

            except Exception as error:

                st.session_state.analysis_complete = False

                st.error("Processing failed.")

                st.code(str(error))

    if st.session_state.analysis_complete:

        st.divider()

        st.success(
            "Your video intelligence report is ready. "
            "Explore the sections using the sidebar."
        )

# -------------------------------------------------
# VIDEO ANALYSIS
# -------------------------------------------------

elif page == "Video Analysis":

    st.title("Video Analysis")

    if not st.session_state.analysis_complete:
        st.info("Upload and analyse a video first.")

    else:

        metadata = load_json("metadata.json")

        if metadata:

            streams = metadata.get("streams", [])

            video_stream = next(
                (s for s in streams if s.get("codec_type") == "video"),
                {}
            )

            audio_stream = next(
                (s for s in streams if s.get("codec_type") == "audio"),
                {}
            )

            duration = float(
                metadata.get("format", {}).get("duration", 0)
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Duration", f"{duration:.2f} sec")

            col2.metric(
                "Resolution",
                f"{video_stream.get('width', 0)} x "
                f"{video_stream.get('height', 0)}"
            )

            col3.metric(
                "Video Codec",
                video_stream.get("codec_name", "N/A")
            )

            col4.metric(
                "Audio Sample Rate",
                f"{audio_stream.get('sample_rate', 'N/A')} Hz"
            )

        st.divider()

        st.subheader("Object Detection")

        detection = load_json("detection_results.json")

        if detection:

            col1, col2 = st.columns(2)

            col1.metric(
                "Frames Processed",
                detection.get("frames_processed", 0)
            )

            col2.metric(
                "Total Detections",
                detection.get("total_objects_detected", 0)
            )

            st.json(detection.get("results", []))

        st.subheader("Scene Detection")

        scenes = load_json("scenes.json")

        if scenes is not None:

            st.write(
                f"Detected scene transitions: {len(scenes)}"
            )

            st.json(scenes)

        st.subheader("Audio Analysis")

        audio_report = load_json("audio_analysis.json")

        if audio_report:
            st.json(audio_report)

        spectrogram = OUTPUT_DIR / "spectrogram.png"

        if spectrogram.exists():

            st.image(
                str(spectrogram),
                caption="Audio Mel Spectrogram"
            )

        st.subheader("Annotated Frames")

        annotated_dir = OUTPUT_DIR / "annotated_frames"

        if annotated_dir.exists():

            images = sorted(
                annotated_dir.glob("*.jpg")
            )

            if images:

                columns = st.columns(3)

                for index, image_path in enumerate(images[:9]):

                    with columns[index % 3]:

                        st.image(
                            str(image_path),
                            caption=image_path.name,
                            use_container_width=True
                        )

# -------------------------------------------------
# TRANSCRIPTION
# -------------------------------------------------

elif page == "Transcription":

    st.title("Speech Intelligence")

    if not st.session_state.analysis_complete:

        st.info("Upload and analyse a video first.")

    else:

        transcript = load_json("transcript.json")

        if transcript:

            st.write(
                "Detected language:",
                transcript.get("language", "Unknown")
            )

            segments = transcript.get("segments", [])

            st.metric(
                "Transcript Segments",
                len(segments)
            )

            for segment in segments:

                st.markdown(
                    f"**[{segment['start']:.2f}s - "
                    f"{segment['end']:.2f}s]** "
                    f"{segment['text']}"
                )

            subtitle_file = OUTPUT_DIR / "subtitles.srt"

            if subtitle_file.exists():

                st.download_button(
                    "Download SRT Subtitles",
                    data=subtitle_file.read_bytes(),
                    file_name="subtitles.srt"
                )

            st.download_button(
                "Download Transcript JSON",
                data=json.dumps(
                    transcript,
                    indent=4,
                    ensure_ascii=False
                ),
                file_name="transcript.json"
            )

        else:

            st.info("No transcript available.")

# -------------------------------------------------
# HIGHLIGHT STUDIO
# -------------------------------------------------

elif page == "Highlight Studio":

    st.title("Highlight Studio")

    st.caption(
        "Watch your video with synchronized subtitles "
        "and explore the spoken content."
    )

    if not st.session_state.analysis_complete:

        st.info("Upload and analyse a video first.")

    else:

        subtitled_video = OUTPUT_DIR / "subtitled_video.mp4"

        if subtitled_video.exists():

            st.subheader("Full Video Preview")

            st.video(str(subtitled_video))

            if st.session_state.subtitles_rendered:

                st.success(
                    "Synchronized subtitles are enabled."
                )

            else:

                st.info(
                    "No speech was detected. Playing the original video."
                )

        st.divider()

        st.subheader("Video Transcript")

        transcript = load_json("transcript.json")

        if transcript:

            segments = transcript.get("segments", [])

            if segments:

                for segment in segments:

                    start = segment["start"]
                    end = segment["end"]

                    with st.container(border=True):

                        st.caption(
                            f"{format_timestamp(start)} – "
                            f"{format_timestamp(end)}"
                        )

                        st.write(segment["text"])

            else:

                st.info("No speech segments were detected.")

        st.divider()

        st.subheader("Existing Preview Clip")

        preview = OUTPUT_DIR / "preview_clip.mp4"

        if preview.exists():

            st.video(str(preview))

            st.download_button(
                "Download Preview Clip",
                data=preview.read_bytes(),
                file_name="preview_clip.mp4",
                mime="video/mp4"
            )

            st.caption(
                "This is the existing fixed-duration preview. "
                "Content-aware highlight selection will be added next."
            )

# -------------------------------------------------
# EXPORT CENTER
# -------------------------------------------------

elif page == "Export Center":

    st.title("Export Center")

    st.caption(
        "Download your processed video assets and reports."
    )

    if not st.session_state.analysis_complete:

        st.info("Upload and analyse a video first.")

    else:

        files = [
            OUTPUT_DIR / "subtitled_video.mp4",
            OUTPUT_DIR / "preview_clip.mp4",
            OUTPUT_DIR / "subtitles.srt",
            OUTPUT_DIR / "spectrogram.png",
            PROCESSED_DIR / "metadata.json",
            PROCESSED_DIR / "transcript.json",
            PROCESSED_DIR / "detection_results.json",
            PROCESSED_DIR / "audio_analysis.json",
            PROCESSED_DIR / "scenes.json"
        ]

        for file_path in files:

            if file_path.exists():

                st.download_button(
                    label=f"Download {file_path.name}",
                    data=file_path.read_bytes(),
                    file_name=file_path.name,
                    key=str(file_path)
                )