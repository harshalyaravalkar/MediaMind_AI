# MediaMind AI – AI-Powered Video Intelligence Platform

---

## Project Objective

The objective of this project was to develop an AI-powered Video Intelligence Platform capable of analysing video content and extracting meaningful information using Computer Vision, Speech Recognition and Audio Processing techniques.

MediaMind AI processes uploaded videos to extract metadata, identify objects, detect potential scene transitions, transcribe spoken content and generate synchronized subtitles.

The application provides an interactive dashboard where users can upload videos, explore analysis results and generate videos with subtitles.

This project demonstrates how multiple AI technologies can be integrated into a single application to automate video analysis and improve content understanding.

---

## Input Video

The application accepts video files in the following formats:

- MP4
- MOV
- MKV

The uploaded video is processed through multiple analysis stages to extract visual and audio information.

---

## Technologies Used

- Python
- Streamlit
- OpenCV
- YOLO11n
- Ultralytics
- Faster-Whisper
- Librosa
- NumPy
- Pandas
- FFmpeg
- FFprobe
- SoundFile
- Matplotlib
- Git and GitHub

---

## Project Workflow

### 1. Video Upload

A video upload interface was developed using Streamlit.

Users can upload video files through the dashboard. The uploaded video is stored locally and passed to the processing pipeline.

### 2. Video Metadata Extraction

FFprobe is used to extract technical information from the uploaded video.

The extracted information includes:

- Video duration
- Video resolution
- Video codec
- Audio codec
- Audio sample rate
- Number of audio channels
- File size

### 3. Frame Extraction

OpenCV is used to extract frames from the uploaded video at predefined time intervals.

The extracted frames are resized and stored for further analysis.

### 4. Scene Detection

A frame similarity-based approach is implemented using OpenCV.

The system compares sampled video frames and identifies potential visual transitions based on changes in frame similarity.

### 5. Object Detection

YOLO11n is used to perform object detection on the extracted video frames.

The model identifies objects present in individual frames and generates bounding boxes with confidence scores.

The detection results are stored in JSON format for further analysis.

### 6. Audio Extraction and Analysis

FFmpeg is used to extract audio from the uploaded video.

Librosa is used to analyse the extracted audio and calculate audio features such as:

- Root Mean Square Energy
- Spectral Centroid
- Zero Crossing Rate
- Mel Spectrogram

These features help in understanding the audio characteristics of the video.

### 7. Speech Recognition and Transcription

Faster-Whisper is used to convert spoken audio into text.

The system generates timestamped transcript segments and detects the spoken language.

The extracted transcript is stored in JSON format.

### 8. Subtitle Generation

The generated transcript is converted into an SRT subtitle file.

Each subtitle contains:

- Start timestamp
- End timestamp
- Recognized speech text

This allows the subtitles to remain synchronized with the corresponding video content.

### 9. Subtitle Rendering

FFmpeg is used to render subtitles directly into the video.

The application generates a separate video containing synchronized subtitles with customized styling.

### 10. Interactive Dashboard

A Streamlit dashboard was developed to bring all the processing components together.

The dashboard includes:

- Dashboard
- Video Analysis
- Transcription
- Highlight Studio
- Export Center

Users can explore video metadata, object detection results, scene information, audio analysis, transcripts and subtitled video outputs.

---

## Application Results

The application successfully integrates multiple video intelligence components into a single processing workflow.

The implemented system can:

- Extract video metadata and sample frames.
- Detect objects in video frames using YOLO11n.
- Identify potential scene transitions.
- Analyse audio using Librosa.
- Transcribe speech using Faster-Whisper.
- Generate timestamped SRT subtitles.
- Render synchronized subtitles into videos.
- Display processing results through an interactive dashboard.

The system uses pretrained models and existing processing techniques to analyse video content without requiring custom model training.

---

## Key Learnings

During the development of this project, I gained practical experience in:

- Computer Vision
- Object Detection
- OpenCV Video Processing
- YOLO Model Integration
- Speech Recognition
- Audio Signal Processing
- Mel Spectrogram Analysis
- Video Metadata Extraction
- FFmpeg and FFprobe
- Subtitle Generation and Synchronization
- Python Application Development
- Streamlit Dashboard Development
- Integrating Multiple AI Components
- Building End-to-End Processing Pipelines

---

## Screenshots

### MediaMind AI Dashboard

<img width="1920" height="873" alt="Screenshot 2026-12-25 195607" src="https://github.com/user-attachments/assets/708679e4-b2f7-4d5c-abc0-bcc96dc95098" />

<img width="1920" height="872" alt="Screenshot 2026-12-25 200150" src="https://github.com/user-attachments/assets/ff06d0fb-f895-4b6c-a478-4e3cd8638ecc" />


### Video Analysis

<img width="1920" height="876" alt="Screenshot 2026-12-25 195522" src="https://github.com/user-attachments/assets/32286f02-3acb-40da-bc2e-df499993cffa" />

### Speech Intelligence and Transcription

<img width="1920" height="867" alt="Screenshot 2026-12-25 195503" src="https://github.com/user-attachments/assets/bb6c2b4b-e24e-4b31-a279-6628434d7749" />

### Highlight Studio with Synchronized Subtitles

<img width="1920" height="871" alt="Screenshot 2026-12-25 195443" src="https://github.com/user-attachments/assets/e69ee4f1-5b37-4ef8-b763-3855b7e2fc46" />

---

## Conclusion

MediaMind AI provided hands-on experience in developing an integrated AI-powered video intelligence application.

By combining computer vision, object detection, speech recognition and audio processing, the project demonstrates how different AI technologies can work together to analyse video content and extract meaningful information.

The project also provided practical experience in building an interactive application that connects multiple processing modules through a unified dashboard.

---

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/harshalyaravalkar/MediaMind_AI.git
```

### 2. Navigate to the project directory

```bash
cd MediaMind_AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install the required dependencies

```bash
pip install -r requirements.txt
```

### 6. Install FFmpeg

Install FFmpeg and ensure that FFmpeg and FFprobe are added to the system PATH.

### 7. Download the YOLO model

Download the YOLO11n pretrained weights and place `yolo11n.pt` in the project root directory.

### 8. Run the application

```bash
streamlit run app/dashboard.py
```

Open the local URL displayed in the terminal to access MediaMind AI.

---

## Requirements

- Python 3.11
- FFmpeg
- FFprobe
- YOLO11n pretrained model weights
- Dependencies listed in `requirements.txt`

---

## Future Improvements

- Content-aware automatic highlight selection.
- Automated extraction of meaningful video clips.
- Customizable subtitle templates and animations.
- Vertical and landscape video generation.
- Improved scene detection.
- Video summarization using Large Language Models.
- FastAPI backend integration.
- Advanced video content search and recommendations.

---

#MediaMindAI #ArtificialIntelligence #ComputerVision #ObjectDetection #YOLO #OpenCV #SpeechRecognition #Whisper #AudioProcessing #FFmpeg #Python #Streamlit #VideoIntelligence #DataScience
