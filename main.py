import json
import os
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"
MAX_VIDEOS = int(os.getenv("MAX_VIDEOS", "110"))
START_INDEX = int(os.getenv("START_INDEX", "0"))

CHANNELS = [{
    "name": "Curiosités du monde",
    "slug": "curiosites-du-monde",
    "tone": "naturel, vivant, curieux et accessible",
    "seconds": 55,
    "hashtags": "#culturegenerale #decouverte #curiosite #shorts",
}]


def load_facts():
    with (ROOT / "facts.json").open(encoding="utf-8") as file:
        facts = json.load(file)
    if not isinstance(facts, list) or not facts:
        raise ValueError("facts.json doit contenir une liste non vide.")
    for number, fact in enumerate(facts, start=1):
        for key in ("title", "fact", "source", "narration"):
            if not isinstance(fact.get(key), str) or not fact[key].strip():
                raise ValueError(f"Sujet #{number}: champ '{key}' manquant.")
    return facts[START_INDEX:START_INDEX + MAX_VIDEOS]


def slugify(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "video"


def make_voiceover(fact, channel=None):
    return fact["narration"].strip()


def timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


def make_srt(voiceover, target_seconds):
    sentences = [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+", voiceover.replace("\n", " "))
        if part.strip()
    ]
    if not sentences:
        return ""
    weights = [max(1, len(sentence.split())) for sentence in sentences]
    total_weight = sum(weights)
    cursor = 0.0
    blocks = []
    for index, (sentence, weight) in enumerate(zip(sentences, weights), start=1):
        duration = target_seconds * weight / total_weight
        blocks.append(
            f"{index}\n{timestamp(cursor)} --> {timestamp(cursor + duration)}\n{sentence}"
        )
        cursor += duration
    return "\n\n".join(blocks) + "\n"


def make_draft(fact, channel):
    voiceover = make_voiceover(fact, channel)
    scenes = fact.get("visual_queries") or [fact.get("visual_query", fact["title"])]
    scene_rows = "\n".join(
        f"| Scène {index} | {query} |" for index, query in enumerate(scenes, 1)
    )
    return f"""# {fact["title"]}

**Chaîne :** {channel["name"]}
**Catégorie :** {fact.get("category", "Découvertes")}
**Durée cible :** environ {channel["seconds"]} secondes
**Style :** narration française naturelle, vivante et conversationnelle

## Titre proposé
{fact["title"]} #Shorts

## Script de voix off
{voiceover}

## Découpage visuel
| Moment | Visuel suggéré |
|---|---|
{scene_rows}

## Description
Une découverte expliquée simplement. Prends quelques secondes pour apprendre quelque chose de nouveau.

## Hashtags
{channel["hashtags"]}

## Source à consulter avant publication
{fact["source"]}

---
- [ ] Source consultée et fait vérifié
- [ ] Droits des images et de la musique vérifiés
- [ ] Voix, sous-titres et montage relus
- [ ] Vidéo visionnée intégralement avant publication
"""


def main():
    facts = load_facts()
    total = 0
    for channel in CHANNELS:
        folder = OUTPUT / channel["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        for index, fact in enumerate(facts, START_INDEX + 1):
            stem = f"{index:03d}-{slugify(fact['title'])}"
            voice = make_voiceover(fact, channel)
            (folder / f"{stem}.md").write_text(make_draft(fact, channel), encoding="utf-8")
            (folder / f"{stem}.txt").write_text(voice + "\n", encoding="utf-8")
            (folder / f"{stem}.srt").write_text(make_srt(voice, channel["seconds"]), encoding="utf-8")
            total += 1
    print(f"{total} scripts, voix off texte et sous-titres préparés pour une seule chaîne.")
    print("Les vidéos doivent être rendues puis vérifiées. Rien n'est publié automatiquement.")


if __name__ == "__main__":
    main()
