# Video Note Extractor

Drop a YouTube link or upload an audio/video file and get timestamped notes, key points, action items, and a searchable transcript automatically. Powered by Groq Whisper for transcription and Llama for structured note extraction.

## How It Works

1. Paste a YouTube URL or upload an audio/video file
2. yt-dlp downloads and extracts the audio at 64kbps
3. Groq Whisper Large V3 Turbo transcribes the audio to text with timestamps
4. Groq Llama 3.3 70B processes the transcript and extracts structured notes
5. You get a clean digest — summary, key points, action items, topics, and timestamped transcript

## Core Concepts

**Audio-to-Text Pipeline** — Whisper is a sequence-to-sequence model trained on 680,000 hours of multilingual audio. It converts raw audio waveforms into accurate text transcripts with timestamps.

**LLM Post-Processing** — Raw transcripts are unstructured text. Llama transforms them into structured JSON with defined fields — summary, key points, action items, and topics. This is the core pattern used in every production speech AI system.

**Unstructured to Structured Data** — The pipeline takes raw video and turns it into queryable, actionable data at each stage: video → audio → transcript → structured notes.

**Context Window Management** — Audio is limited to 10 minutes and 64kbps to stay within Groq Whisper's 25MB file size limit while maintaining speech quality.

## Tech Stack

- Flask — Python web framework
- Groq Whisper Large V3 Turbo — Speech-to-text transcription
- Groq Llama 3.3 70B — Structured note extraction
- yt-dlp — YouTube audio extraction
- FFmpeg — Audio processing and compression
- Python dotenv — Environment variable management

## Getting Started

### 1. Clone the repository
```
git clone https://github.com/Sachi1312/video-note-extractor.git
cd video-note-extractor
```

### 2. Install dependencies
```
pip install flask groq yt-dlp python-dotenv
```

### 3. Install FFmpeg

Windows:
```
winget install ffmpeg
```

### 4. Create .env file
```
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the app
```
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Supported Input Formats

- YouTube URLs (videos up to 10 minutes)
- Audio files: MP3, WAV, M4A
- Video files: MP4, WEBM

## Output

- **Summary** — 2-3 sentence overview of the content
- **Topics Covered** — Main themes identified in the video
- **Key Points** — Core insights and learnings
- **Action Items** — Actionable takeaways
- **Timestamped Transcript** — First 20 segments with timestamps
- **Full Transcript** — Complete text of the audio

## Project Structure
```
video-note-extractor/
├── app.py              # Flask backend and AI pipeline
├── templates/
│   └── index.html      # Frontend UI
├── .env                # API keys (never commit this)
├── .gitignore
└── README.md
```

## Limitations

- YouTube videos are limited to the first 10 minutes due to Groq Whisper's 25MB file size limit
- Some YouTube videos may be restricted and cannot be downloaded
- Uploaded files must be under 25MB
