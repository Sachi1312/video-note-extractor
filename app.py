from flask import Flask, request, jsonify, render_template
from groq import Groq
from dotenv import load_dotenv
import yt_dlp
import os
import tempfile
import json

load_dotenv()

app = Flask(__name__)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def download_youtube_audio(url):
    temp_dir = tempfile.mkdtemp()
    output_path = os.path.join(temp_dir, "audio.mp3")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(temp_dir, "audio.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            # Why 64? Lower quality = smaller file size
            # 64kbps is enough for speech, not music
            "preferredquality": "64",
        }],
        # Limit to first 10 minutes max
        "postprocessor_args": [
            "-t", "600"
        ],
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "YouTube Video")

    return output_path, title


def transcribe_audio(audio_path):
    with open(audio_path, "rb") as audio_file:
        transcription = groq_client.audio.transcriptions.create(
            file=(os.path.basename(audio_path), audio_file.read()),
            model="whisper-large-v3-turbo",
            response_format="verbose_json",
            timestamp_granularities=["segment"]
        )
    return transcription


def extract_notes(transcript_text, title):
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are an expert note-taker that extracts structured, actionable notes from transcripts."
            },
            {
                "role": "user",
                "content": f"""Here is a transcript from: "{title}"

{transcript_text}

Extract and return ONLY a valid JSON object in this exact format:
{{
    "summary": "2-3 sentence overview of the entire content",
    "key_points": [
        "key point 1",
        "key point 2",
        "key point 3"
    ],
    "action_items": [
        "action item 1",
        "action item 2"
    ],
    "topics_covered": [
        "topic 1",
        "topic 2"
    ]
}}

Be concise and actionable. Extract real insights, not filler."""
            }
        ],
        max_tokens=1000
    )

    raw = response.choices[0].message.content.strip()
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        return json.loads(raw)
    except:
        return {
            "summary": raw,
            "key_points": [],
            "action_items": [],
            "topics_covered": []
        }


def parse_segments(transcription):
    segments = []
    if hasattr(transcription, "segments") and transcription.segments:
        for seg in transcription.segments[:20]:
            if isinstance(seg, dict):
                segments.append({
                    "start": round(seg.get("start", 0)),
                    "end": round(seg.get("end", 0)),
                    "text": seg.get("text", "").strip()
                })
            else:
                segments.append({
                    "start": round(seg.start),
                    "end": round(seg.end),
                    "text": seg.text.strip()
                })
    return segments


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/process-url", methods=["POST"])
def process_url():
    data = request.get_json()
    url = data.get("url", "").strip()

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    try:
        audio_path, title = download_youtube_audio(url)
        transcription = transcribe_audio(audio_path)
        transcript_text = transcription.text
        segments = parse_segments(transcription)
        notes = extract_notes(transcript_text, title)

        try:
            os.remove(audio_path)
        except:
            pass

        return jsonify({
            "title": title,
            "transcript": transcript_text,
            "segments": segments,
            "notes": notes
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/process-file", methods=["POST"])
def process_file():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    try:
        temp_dir = tempfile.mkdtemp()
        file_path = os.path.join(temp_dir, file.filename)
        file.save(file_path)

        transcription = transcribe_audio(file_path)
        transcript_text = transcription.text
        segments = parse_segments(transcription)
        notes = extract_notes(transcript_text, file.filename)

        try:
            os.remove(file_path)
        except:
            pass

        return jsonify({
            "title": file.filename,
            "transcript": transcript_text,
            "segments": segments,
            "notes": notes
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)