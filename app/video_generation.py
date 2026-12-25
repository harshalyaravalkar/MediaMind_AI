
import cv2
import subprocess

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def create_title_card(output_path):

    width = 720
    height = 1280

    # Create dark background
    image = Image.new(
        "RGB",
        (width, height),
        (15, 20, 35)
    )

    draw = ImageDraw.Draw(image)

    # Load Windows font
    font_path = "C:/Windows/Fonts/arial.ttf"

    title_font = ImageFont.truetype(
        font_path, 62
    )

    subtitle_font = ImageFont.truetype(
        font_path, 30
    )

    small_font = ImageFont.truetype(
        font_path, 22
    )

    # Accent line
    draw.rounded_rectangle(
        (70, 400, 650, 408),
        radius=4,
        fill=(0, 180, 255)
    )

    # Main title
    draw.text(
        (70, 475),
        "MEDIAMIND AI",
        font=title_font,
        fill=(255, 255, 255)
    )

    # Subtitle
    draw.text(
        (70, 580),
        "AI VIDEO INTELLIGENCE",
        font=subtitle_font,
        fill=(0, 190, 255)
    )

    draw.text(
        (70, 665),
        "Object Detection",
        font=small_font,
        fill=(210, 215, 230)
    )

    draw.text(
        (70, 710),
        "Audio Analysis",
        font=small_font,
        fill=(210, 215, 230)
    )

    draw.text(
        (70, 755),
        "Automated Video Generation",
        font=small_font,
        fill=(210, 215, 230)
    )

    draw.text(
        (70, 1150),
        "POWERED BY PYTHON AND AI",
        font=small_font,
        fill=(140, 150, 170)
    )

    image.save(output_path)

    print("Title card created:", output_path)

def run_ffmpeg(command):

    subprocess.run(
        command,
        check=True
    )

def create_intro_video(title_image, intro_video):

    command = [
        "ffmpeg",
        "-y",
        "-loop", "1",
        "-framerate", "30",
        "-i", str(title_image),
        "-t", "3",
        "-vf", "format=yuv420p",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "28",
        str(intro_video)
    ]

    run_ffmpeg(command)

    print("Intro video generated!")

def generate_final_video(
    intro_video,
    original_video,
    output_video
):

    command = [
        "ffmpeg",
        "-y",
        "-i", str(intro_video),
        "-i", str(original_video),

        "-filter_complex",
        (
            "[0:v]fps=30,"
            "scale=720:1280:force_original_aspect_ratio=decrease,"
            "pad=720:1280:(ow-iw)/2:(oh-ih)/2,"
            "setsar=1,format=yuv420p[v0];"

            "[1:v]fps=30,"
            "scale=720:1280:force_original_aspect_ratio=decrease,"
            "pad=720:1280:(ow-iw)/2:(oh-ih)/2,"
            "setsar=1,format=yuv420p[v1];"

            "[v0][v1]concat=n=2:v=1:a=0[v]"
        ),

        "-map", "[v]",
        "-map", "1:a?",

        "-af", "adelay=3000|3000",

        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "28",

        "-c:a", "aac",
        "-b:a", "128k",

        "-movflags", "+faststart",

        str(output_video)
    ]

    run_ffmpeg(command)

    print("Final video generated:", output_video)

def create_highlight(video_path, output_path):

    command = [
        "ffmpeg",
        "-y",
        "-ss", "5",
        "-i", str(video_path),
        "-t", "15",
        "-vf",
        "scale=720:1280:force_original_aspect_ratio=decrease,"
        "pad=720:1280:(ow-iw)/2:(oh-ih)/2",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "28",
        "-c:a", "aac",
        str(output_path)
    ]

    run_ffmpeg(command)

    print("Highlight clip generated:", output_path)

def main():

    root = Path(__file__).resolve().parent.parent

    video_path = root / "data" / "input" / "sample.mp4"

    output_dir = root / "data" / "output"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    title_image = output_dir / "title_card.png"

    intro_video = output_dir / "intro.mp4"

    final_video = output_dir / "mediamind_final.mp4"

    highlight_video = output_dir / "highlight_clip.mp4"

    print("\n1. Creating title card...")

    create_title_card(title_image)

    print("\n2. Generating intro video...")

    create_intro_video(
        title_image,
        intro_video
    )

    print("\n3. Combining intro and original video...")

    generate_final_video(
        intro_video,
        video_path,
        final_video
    )

    print("\n4. Generating highlight clip...")

    create_highlight(
        video_path,
        highlight_video
    )

    print("\nAll video generation tasks completed!")

if __name__ == "__main__":
    main()