
import subprocess
import json
import librosa
import librosa.display
import matplotlib.pyplot as plt
import numpy as np

from pathlib import Path
from faster_whisper import WhisperModel


def extract_audio(video_path, audio_path):

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(audio_path)
    ]

    subprocess.run(command, check=True)

    print("Audio extracted successfully!")


def transcribe_audio(audio_path):

    print("Loading Whisper tiny model...")

    model = WhisperModel(
        "tiny",
        device="cpu",
        compute_type="int8",
        cpu_threads=4,
        num_workers=1
    )

    segments, info = model.transcribe(
        str(audio_path),
        beam_size=1,
        vad_filter=True
    )

    transcript = []

    srt_content = []

    for index, segment in enumerate(segments, start=1):

        item = {
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip()
        }

        transcript.append(item)

        def format_time(seconds):

            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            milliseconds = int((seconds % 1) * 1000)

            return (
                f"{hours:02}:"
                f"{minutes:02}:"
                f"{secs:02},"
                f"{milliseconds:03}"
            )

        srt_content.append(
            f"{index}\n"
            f"{format_time(segment.start)} --> "
            f"{format_time(segment.end)}\n"
            f"{segment.text.strip()}\n"
        )

    return transcript, srt_content, info


def analyse_audio(audio_path, output_dir):

    print("Analysing audio using Librosa...")

    audio, sr = librosa.load(
        str(audio_path),
        sr=16000,
        mono=True
    )

    duration = librosa.get_duration(
        y=audio,
        sr=sr
    )

    rms = librosa.feature.rms(y=audio)

    spectral_centroid = librosa.feature.spectral_centroid(
        y=audio,
        sr=sr
    )

    zero_crossing = librosa.feature.zero_crossing_rate(
        audio
    )

    # Generate spectrogram
    mel_spec = librosa.feature.melspectrogram(
        y=audio,
        sr=sr,
        n_mels=64
    )

    mel_db = librosa.power_to_db(
        mel_spec,
        ref=np.max
    )

    plt.figure(figsize=(10, 4))

    librosa.display.specshow(
        mel_db,
        sr=sr,
        x_axis="time",
        y_axis="mel"
    )

    plt.colorbar(format="%+2.0f dB")

    plt.title("Audio Mel Spectrogram")

    plt.tight_layout()

    plt.savefig(
        output_dir / "spectrogram.png",
        dpi=120
    )

    plt.close()

    report = {
        "duration_seconds": round(duration, 2),
        "sample_rate": sr,
        "channels": 1,
        "mean_rms": round(float(rms.mean()), 4),
        "mean_spectral_centroid": round(
            float(spectral_centroid.mean()), 2
        ),
        "mean_zero_crossing_rate": round(
            float(zero_crossing.mean()), 4
        )
    }

    return report


def main():

    root = Path(__file__).resolve().parent.parent

    video_path = root / "data" / "input" / "sample.mp4"

    processed_dir = root / "data" / "processed"
    output_dir = root / "data" / "output"

    processed_dir.mkdir(exist_ok=True, parents=True)
    output_dir.mkdir(exist_ok=True, parents=True)

    audio_path = processed_dir / "audio.wav"

    print("\n1. Extracting audio...")

    extract_audio(video_path, audio_path)

    print("\n2. Running speech recognition...")

    transcript, subtitles, info = transcribe_audio(
        audio_path
    )

    transcript_report = {
        "language": info.language,
        "language_probability": info.language_probability,
        "segments": transcript
    }

    with open(
        processed_dir / "transcript.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            transcript_report,
            file,
            indent=4,
            ensure_ascii=False
        )

    with open(
        output_dir / "subtitles.srt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write("\n".join(subtitles))

    print("Detected language:", info.language)
    print("Transcript segments:", len(transcript))

    print("\n3. Analysing audio...")

    audio_report = analyse_audio(
        audio_path,
        output_dir
    )

    with open(
        processed_dir / "audio_analysis.json",
        "w"
    ) as file:

        json.dump(
            audio_report,
            file,
            indent=4
        )

    print("\nAudio analysis completed!")

    print(json.dumps(audio_report, indent=4))

    print("\nAll audio processing tasks completed!")


if __name__ == "__main__":
    main()
