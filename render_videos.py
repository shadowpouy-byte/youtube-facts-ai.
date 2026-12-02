import math
import random
import wave
from pathlib import Path

import edge_tts
import asyncio
import json
import subprocess
import textwrap
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw
from main import CHANNELS, load_facts, make_srt, make_voiceover, slugify

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"
ASSETS = ROOT / "assets"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VOICES = {"curiosites-du-monde": "fr-FR-DeniseNeural"}
WIDTH, HEIGHT, FPS = 1080, 1920, 30
IMAGE_CACHE = {}

def run(command):
    subprocess.run(command, check=True)

def timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"

def audio_duration(path):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)], check=True, capture_output=True, text=True)
    return float(result.stdout.strip())

async def create_audio(text, voice, destination):
    await edge_tts.Communicate(text, voice, rate="-5%", volume="+0%").save(str(destination))

def make_original_music(path, duration, seed):
    """Crée une nappe instrumentale originale, sans morceau commercial ni sample."""
    sample_rate = 22050
    total = int(sample_rate * duration)
    chords = [
        (110.00, 164.81, 220.00),
        (98.00, 146.83, 196.00),
        (130.81, 196.00, 261.63),
        (87.31, 130.81, 174.61),
    ]
    rng = random.Random(seed)
    phases = [rng.random() * math.tau for _ in range(3)]
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        chunk = bytearray()
        for i in range(total):
            t = i / sample_rate
            chord = chords[int(t // 8) % len(chords)]
            fade = min(1.0, t / 1.5, max(0.0, (duration - t) / 2.0))
            swell = 0.72 + 0.28 * math.sin(math.tau * t / 12.0)
            value = 0.0
            for j, frequency in enumerate(chord):
                value += math.sin(math.tau * frequency * t + phases[j]) / (j + 1)
            value += 0.16 * math.sin(math.tau * (chord[0] * 2) * t)
            sample = int(max(-1.0, min(1.0, value * 0.075 * swell * fade)) * 32767)
            chunk.extend(sample.to_bytes(2, "little", signed=True))
            if len(chunk) >= 65536:
                wav.writeframesraw(chunk)
                chunk.clear()
        if chunk:
            wav.writeframesraw(chunk)

def make_fallback_background(path, seed):
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    phase = (seed * 37) % 120
    for y in range(HEIGHT):
        t = y / HEIGHT
        for x in range(WIDTH):
            glow = max(0.0, 1.0 - (((x - WIDTH * 0.72) / 850) ** 2 + ((y - HEIGHT * 0.28) / 950) ** 2))
            pixels[x, y] = (int(10 + 20*t + 18*glow), int(8 + 5*t + 10*glow), int(28 + 35*t + 38*glow))
    draw = ImageDraw.Draw(image, "RGBA")
    draw.ellipse((70+phase, 300, 930+phase, 1160), outline=(150,100,220,100), width=7)
    draw.ellipse((230,500,850,1120), outline=(90,160,230,90), width=5)
    for i in range(24):
        x, y = (i*197+seed*83)%WIDTH, (i*311+seed*47)%HEIGHT
        r = 3 + i%4
        draw.ellipse((x-r,y-r,x+r,y+r), fill=(220,210,255,170))
    image.save(path, quality=92)

def commons_images(queries, destination_dir, limit=4):
    destination_dir.mkdir(parents=True, exist_ok=True)
    found, seen = [], set()
    for query in queries:
        params = {"action":"query","generator":"search","gsrsearch":f"filetype:bitmap {query}",
            "gsrnamespace":6,"gsrlimit":15,"prop":"imageinfo","iiprop":"url|extmetadata",
            "iiurlwidth":1400,"format":"json"}
        url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(url, headers={"User-Agent":"FactsShortsGenerator/1.1 (educational project)"})
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                payload = json.loads(response.read().decode("utf-8"))
            pages = payload.get("query", {}).get("pages", {})
            for page in pages.values():
                info = (page.get("imageinfo") or [{}])[0]
                meta = info.get("extmetadata", {})
                license_name = meta.get("LicenseShortName", {}).get("value", "")
                upper = license_name.upper()
                if "NC" in upper or "ND" in upper:
                    continue
                if not (upper.startswith("CC0") or "PUBLIC DOMAIN" in upper or upper.startswith("CC BY")):
                    continue
                image_url = info.get("thumburl") or info.get("url")
                if not image_url or image_url in seen:
                    continue
                seen.add(image_url)
                target = destination_dir / f"scene-{len(found)+1:02d}.jpg"
                image_request = urllib.request.Request(image_url, headers={"User-Agent":"FactsShortsGenerator/1.1"})
                with urllib.request.urlopen(image_request, timeout=35) as response:
                    target.write_bytes(response.read())
                found.append({
                    "path": target,
                    "title": page.get("title","Image Wikimedia Commons"),
                    "artist": meta.get("Artist",{}).get("value","Auteur non indiqué"),
                    "license": license_name,
                    "license_url": meta.get("LicenseUrl",{}).get("value",""),
                    "source_url": info.get("descriptionurl",""),
                })
                if len(found) >= limit:
                    return found
        except Exception as error:
            print(f"Recherche visuelle « {query} » indisponible : {error}")
    return found

def make_scene_video(images, duration, destination, workdir):
    per_scene = duration / max(1, len(images))
    concat = workdir / "scenes.txt"
    lines = []
    for image in images:
        escaped = str(image).replace("'", "'\\''")
        lines.extend([f"file '{escaped}'", f"duration {per_scene:.4f}"])
    escaped = str(images[-1]).replace("'", "'\\''")
    lines.append(f"file '{escaped}'")
    concat.write_text("\n".join(lines)+"\n", encoding="utf-8")
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-t",f"{duration:.3f}",
         "-vf",f"fps={FPS},scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},"
               f"zoompan=z='min(zoom+0.00035,1.07)':d=1:s={WIDTH}x{HEIGHT}:fps={FPS}",
         "-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(destination)])

def render_one(fact, channel, index):
    folder = OUTPUT / channel["slug"]
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{index:02d}-{slugify(fact['title'])}"
    audio, subtitles = folder/f"{stem}.mp3", folder/f"{stem}.srt"
    title_file, video = folder/f"{stem}-titre.txt", folder/f"{stem}.mp4"
    credits, music = folder/f"{stem}-credits.txt", folder/f"{stem}-musique.wav"
    workdir = folder / f"{stem}-scenes"
    workdir.mkdir(exist_ok=True)

    voiceover = make_voiceover(fact, channel)
    asyncio.run(create_audio(voiceover, VOICES[channel["slug"]], audio))
    duration = audio_duration(audio)
    subtitles.write_text(make_srt(voiceover, duration), encoding="utf-8")
    title_file.write_text(textwrap.fill(fact["title"], width=24), encoding="utf-8")

    queries = fact.get("visual_queries") or [fact.get("visual_query", fact["title"]),
        fact.get("visual_query", fact["title"])+" NASA", fact.get("visual_query", fact["title"])+" close up"]
    cache_key = tuple(queries)
    if cache_key not in IMAGE_CACHE:
        IMAGE_CACHE[cache_key] = commons_images(queries, workdir, limit=4)
    image_info = IMAGE_CACHE[cache_key]
    images = [item["path"] for item in image_info]
    if not images:
        images = []
        for scene_number in range(1, 4):
            fallback = workdir / f"scene-fallback-{scene_number}.jpg"
            make_fallback_background(fallback, index * 10 + scene_number)
            images.append(fallback)
        credit_text = "Trois fonds graphiques originaux générés par le projet. Aucun visuel tiers utilisé.\n"
    else:
        while len(images) < 3:
            images.append(images[len(images) % len(images)])
        credit_text = "\n\n".join(
            f"Image : {item['title']}\nAuteur : {item['artist']}\nLicence : {item['license']} {item['license_url']}\nSource : {item['source_url']}"
            for item in image_info
        ) + "\n"
    credits.write_text(credit_text, encoding="utf-8")

    scene_video = workdir/"slideshow.mp4"
    make_scene_video(images, duration, scene_video, workdir)
    make_original_music(music, duration, index)
    video_filter = (
        f"drawtext=fontfile={FONT}:textfile={title_file}:fontcolor=white:fontsize=68:"
        "x=(w-text_w)/2:y=250:box=1:boxcolor=0x5D3A80@0.82:boxborderw=30,"
        f"subtitles={subtitles}:force_style='FontName=DejaVu Sans,FontSize=10,Outline=2,Shadow=1,Alignment=2,MarginV=18'"
    )
    run(["ffmpeg","-y","-i",str(scene_video),"-i",str(audio),"-i",str(music),
         "-filter_complex","[1:a]volume=1.0[voice];[2:a]volume=0.13[music];[voice][music]amix=inputs=2:duration=first:dropout_transition=2[a]",
         "-map","0:v","-map","[a]","-vf",video_filter,"-t",f"{duration:.3f}","-r",str(FPS),
         "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
         "-shortest","-movflags","+faststart",str(video)])
    print(f"Vidéo créée : {video.relative_to(ROOT)}")

def main():
    facts = load_facts()
    for channel in CHANNELS:
        for index, fact in enumerate(facts, start=int(__import__('os').getenv('START_INDEX', '0')) + 1):
            render_one(fact, channel, index)
    print(f"Génération terminée : {len(facts)*len(CHANNELS)} vidéos.")
    print("Chaque vidéo utilise un diaporama, une musique instrumentale originale, une voix française et des sous-titres.")
    print("Aucune publication YouTube n'est effectuée automatiquement.")

if __name__ == "__main__":
    main()
