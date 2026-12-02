import asyncio
import json
import subprocess
import textwrap
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw
import edge_tts

from main import CHANNELS, load_facts, make_srt, make_voiceover, slugify

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"
ASSETS = ROOT / "assets"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

VOICES = {
    "faits-incroyables": "fr-FR-HenriNeural",
    "le-saviez-vous": "fr-FR-DeniseNeural",
}
WIDTH, HEIGHT = 1080, 1920
FPS = 30


def run(command):
    subprocess.run(command, check=True)


def safe_text(value):
    return str(value).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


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
    await edge_tts.Communicate(text, voice).save(str(destination))


def make_fallback_background(path, seed):
    # Fond original généré localement : aucun visuel tiers ni droit d'image requis.
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    phase = (seed * 37) % 120
    for y in range(HEIGHT):
        t = y / HEIGHT
        for x in range(WIDTH):
            glow = max(0.0, 1.0 - (((x - WIDTH * 0.72) / 850) ** 2
                                   + ((y - HEIGHT * 0.28) / 950) ** 2))
            pixels[x, y] = (
                int(10 + 20 * t + 18 * glow),
                int(8 + 5 * t + 10 * glow),
                int(28 + 35 * t + 38 * glow),
            )
    draw = ImageDraw.Draw(image, "RGBA")
    draw.ellipse((70 + phase, 300, 930 + phase, 1160),
                 outline=(150, 100, 220, 100), width=7)
    draw.ellipse((230, 500, 850, 1120),
                 outline=(90, 160, 230, 90), width=5)
    for i in range(24):
        x = (i * 197 + seed * 83) % WIDTH
        y = (i * 311 + seed * 47) % HEIGHT
        radius = 3 + (i % 4)
        draw.ellipse((x-radius, y-radius, x+radius, y+radius),
                     fill=(220, 210, 255, 170))
    image.save(path, quality=92)


def commons_image(query, destination):
    # Ne récupère que les images dont la licence autorise la réutilisation.
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6,
        "gsrlimit": 12,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "iiurlwidth": 1200,
        "format": "json",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url, headers={"User-Agent": "FactsShortsGenerator/1.0 (educational project)"}
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
        pages = payload.get("query", {}).get("pages", {})
        keywords = [word.lower() for word in query.split() if len(word) > 3]
        allowed = ("CC0", "Public domain", "CC BY", "CC BY-SA")
        for page in pages.values():
            page_title = page.get("title", "").lower()
            if keywords and keywords[0] not in page_title:
                continue
            info = (page.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata", {})
            license_name = meta.get("LicenseShortName", {}).get("value", "")
            license_upper = license_name.upper()
            if "NC" in license_upper or "ND" in license_upper:
                continue
            if not (license_upper.startswith("CC0") or "PUBLIC DOMAIN" in license_upper or license_upper.startswith("CC BY")):
                continue
            image_url = info.get("thumburl") or info.get("url")
            if not image_url:
                continue
            image_request = urllib.request.Request(
                image_url, headers={"User-Agent": "FactsShortsGenerator/1.0"}
            )
            with urllib.request.urlopen(image_request, timeout=30) as response:
                destination.write_bytes(response.read())
            artist = meta.get("Artist", {}).get("value", "Auteur non indiqué")
            license_url = meta.get("LicenseUrl", {}).get("value", "")
            return {
                "file": str(destination),
                "title": page.get("title", "Image Wikimedia Commons"),
                "artist": artist,
                "license": license_name,
                "license_url": license_url,
                "source_url": info.get("descriptionurl", ""),
            }
    except Exception as error:
        print(f"Image Commons indisponible pour « {query} » : {error}")
    return None


def render_one(fact, channel, index):
    folder = OUTPUT / channel["slug"]
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{index:02d}-{slugify(fact['title'])}"
    audio = folder / f"{stem}.mp3"
    subtitles = folder / f"{stem}.srt"
    title_file = folder / f"{stem}-titre.txt"
    video = folder / f"{stem}.mp4"
    credits = folder / f"{stem}-credits.txt"
    background = folder / f"{stem}-fond.jpg"

    voiceover = make_voiceover(fact, channel)
    asyncio.run(create_audio(voiceover, VOICES[channel["slug"]], audio))
    duration = audio_duration(audio)
    subtitles.write_text(make_srt(voiceover, duration), encoding="utf-8")
    title_file.write_text(textwrap.fill(fact["title"], width=24), encoding="utf-8")

    image_info = commons_image(fact.get("visual_query", fact["title"]), background)
    if image_info:
        credit_text = (
            f"Image : {image_info['title']}\n"
            f"Auteur : {image_info['artist']}\n"
            f"Licence : {image_info['license']} {image_info['license_url']}\n"
            f"Source : {image_info['source_url']}\n"
        )
        print(f"Image réutilisable trouvée : {image_info['title']}")
    else:
        make_fallback_background(background, index)
        credit_text = "Fond graphique original généré par le projet. Aucun visuel tiers utilisé.\n"
    credits.write_text(credit_text, encoding="utf-8")

    frames = max(1, int(duration * FPS))
    video_filter = (
        f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},"
        f"zoompan=z='min(zoom+0.00035,1.08)':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},"
        f"drawtext=fontfile={FONT}:textfile={title_file}:"
        "fontcolor=white:fontsize=68:x=(w-text_w)/2:y=250:"
        "box=1:boxcolor=0x5D3A80@0.82:boxborderw=30,"
        f"subtitles={subtitles}:force_style="
        "'FontName=DejaVu Sans,FontSize=10,Outline=2,Shadow=1,Alignment=2,MarginV=18'"
    )
    run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(background), "-i", str(audio),
        "-vf", video_filter, "-t", f"{duration:.3f}", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
        str(video),
    ])
    print(f"Vidéo créée : {video.relative_to(ROOT)}")


def main():
    facts = load_facts()
    for channel in CHANNELS:
        for index, fact in enumerate(facts, start=1):
            render_one(fact, channel, index)
    print("Génération terminée. Vérifier les vidéos et les crédits avant publication.")
    print("Aucune publication YouTube n'est effectuée automatiquement.")


if __name__ == "__main__":
    main()
