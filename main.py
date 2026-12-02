import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"

CHANNELS = [
    {
        "name": "Faits Incroyables",
        "slug": "faits-incroyables",
        "tone": "énergique, mystérieux et accessible",
        "seconds": 20,
        "hashtags": "#faits #incroyable #shorts",
    },
    {
        "name": "Le Saviez-Vous",
        "slug": "le-saviez-vous",
        "tone": "curieux, clair et pédagogique",
        "seconds": 25,
        "hashtags": "#savoirculture #culturegenerale #shorts",
    },
]


def load_facts():
    with (ROOT / "facts.json").open(encoding="utf-8") as file:
        facts = json.load(file)
    if not isinstance(facts, list) or not facts:
        raise ValueError("facts.json doit contenir une liste non vide.")
    for number, fact in enumerate(facts, start=1):
        for key in ("title", "fact", "source"):
            if not isinstance(fact.get(key), str) or not fact[key].strip():
                raise ValueError(f"Fait #{number}: champ '{key}' manquant.")
    return facts


def slugify(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "fait"


def make_voiceover(fact, channel=None):
    detail = fact.get("narration", fact["fact"]).strip()
    if channel and channel["slug"] == "faits-incroyables":
        intro = "Tu ne vas pas le croire : "
        outro = "Incroyable, non ?"
    else:
        intro = "Le savais-tu ? "
        outro = "Voilà une info étonnante à retenir !"
    return f"{intro}{detail}\n\n{outro}"


def timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


def make_srt(voiceover, target_seconds):
    # Découpe en phrases et répartit le temps selon leur longueur.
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
        start = cursor
        end = cursor + duration
        blocks.append(
            f"{index}\n{timestamp(start)} --> {timestamp(end)}\n{sentence}"
        )
        cursor = end
    return "\n\n".join(blocks) + "\n"


def make_draft(fact, channel):
    title = fact["title"].strip()
    source = fact["source"].strip()
    voiceover = make_voiceover(fact, channel)
    return f"""# {title}

**Chaîne :** {channel["name"]}
**Durée cible :** {channel["seconds"]} secondes
**Ton :** {channel["tone"]}

## Titre proposé
{title} 😮 #Shorts

## Script de voix off
{voiceover}

## Découpage vidéo
| Temps indicatif | Visuel / texte à l'écran |
|---|---|
| 0–3 s | Accroche visuelle + question : « Tu savais ça ? » |
| 3–15 s | Illustration du sujet, avec le mot-clé affiché |
| 15–35 s | Explication du fait avec des visuels complémentaires |
| Fin | Rappel du fait + « Tu le savais ? » |

## Description proposée
{title}

Une petite découverte à partager. Vérifie les informations et les visuels avant publication.

## Hashtags
{channel["hashtags"]}

## Source à vérifier impérativement
{source}

---
**Contrôle avant publication**
- [ ] Source fiable consultée et information confirmée
- [ ] Visuels autorisés ou libres d'utilisation
- [ ] Prononciation et sous-titres vérifiés
- [ ] Vidéo relue par un adulte responsable
"""


def main():
    facts = load_facts()
    OUTPUT.mkdir(exist_ok=True)
    total = 0

    for channel in CHANNELS:
        channel_dir = OUTPUT / channel["slug"]
        channel_dir.mkdir(exist_ok=True)
        for index, fact in enumerate(facts, start=1):
            filename = f"{index:02d}-{slugify(fact['title'])}"
            voiceover = make_voiceover(fact, channel)
            (channel_dir / f"{filename}.md").write_text(
                make_draft(fact, channel), encoding="utf-8"
            )
            (channel_dir / f"{filename}.txt").write_text(
                voiceover + "\n", encoding="utf-8"
            )
            (channel_dir / f"{filename}.srt").write_text(
                make_srt(voiceover, channel["seconds"]), encoding="utf-8"
            )
            print(f"Brouillon, voix off et sous-titres créés : {filename}")
            total += 1

    print(f"\nTerminé : {total} lots créés dans le dossier output/.")
    print("Aucune vidéo n'a été publiée ni mise en ligne.")


if __name__ == "__main__":
    main()
