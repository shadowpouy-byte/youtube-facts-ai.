import asyncio
import subprocess
import textwrap
from pathlib import Path

import edge_tts

from main import CHANNELS, load_facts, make_srt, make_voiceover

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

VOICES = {
    "faits-incroyables": "fr-FR-HenriNeural",
    "le-saviez-vous": "fr-FR-DeniseNeural",
}


def run(command):
    subprocess.run(command, check=True)


def audio_duration(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())


async def create_audio(text, voice, destination):
    communicator = edge_tts.Communicate(text, voice)
    await communicator.save(str(destination))


def render_one(fact, channel, index):
    folder = OUTPUT / channel["slug"]
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{index:02d}-{fact['title'].lower().replace(' ', '-')}"
    audio = folder / f"{stem}.mp3"
    subtitles = folder / f"{stem}.srt"
    title_file = folder / f"{stem}-titre.txt"
    video = folder / f"{stem}.mp4"

    voiceover = make_voiceover(fact)
    asyncio.run(create_audio(voiceover, VOICES[channel["slug"]], audio))
    duration = audio_duration(audio)
    subtitles.write_text(make_srt(voiceover, duration), encoding="utf-8")
    title_file.write_text(textwrap.fill(fact["title"], width=24), encoding="utf-8")

    video_filter = (
        f"drawtext=fontfile={FONT}:textfile={title_file}:"
        "fontcolor=white:fontsize=68:x=(w-text_w)/2:y=220:"
        "box=1:boxcolor=0x5D3A80@0.85:boxborderw=28,"
        f"subtitles={subtitles}:force_style="
        "'FontName=DejaVu Sans,FontSize=50,Outline=3,Shadow=1,Alignment=2,MarginV=300'"
    )
    run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=0x100B24:s=1080x1920:r=30:d={duration:.3f}",
        "-i", str(audio),
        "-vf", video_filter,
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
        str(video),
    ])
    print(f"Vidéo créée : {video.relative_to(ROOT)}")


def main():
    facts = load_facts()
    for channel in CHANNELS:
        for index, fact in enumerate(facts, start=1):
            render_one(fact, channel, index)
    print("Toutes les vidéos sont prêtes. Aucune publication automatique n'a été effectuée.")


if __name__ == "__main__":
    main()
