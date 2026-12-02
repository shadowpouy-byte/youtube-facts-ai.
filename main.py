import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"

CHANNELS = [
    {
        "name": "Faits Incroyables",
        "slug": "faits-incroyables",
        "tone": "énergique, mystérieux et accessible",
        "seconds": 45,
        "hashtags": "#faits #incroyable #shorts",
    },
    {
        "name": "Le Saviez-Vous",
        "slug": "le-saviez-vous",
        "tone": "curieux, clair et pédagogique",
        "seconds": 60,
        "hashtags": "#savoirculture #culturegenerale #shorts",
    },
]


def load_facts():
    path = ROOT / "facts.json"
    with path.open(encoding="utf-8") as file:
        facts = json.load(file)
    if not isinstance(facts, list) or not facts:
        raise ValueError("facts.json doit contenir une liste non vide.")
    for number, fact in enumerate(facts, start=1):
        for key in ("title", "fact", "source"):
            if not isinstance(fact.get(key), str) or not fact[key].strip():
                raise ValueError(f"Fait #{number}: champ '{key}' manquant.")
    return facts


def slugify(value):
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "fait"


def make_draft(fact, channel):
    title = fact["title"].strip()
    detail = fact["fact"].strip()
    source = fact["source"].strip()
    return f"""# {title}

**Chaîne :** {channel["name"]}
**Durée cible :** {channel["seconds"]} secondes
**Ton :** {channel["tone"]}

## Titre proposé
{title} 😮 #Shorts

## Script de voix off
Tu savais que {detail}

C'est un fait étonnant, mais bien réel !
Et toi, tu le connaissais ? Dis-le en commentaire !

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
            filename = f"{index:02d}-{slugify(fact['title'])}.md"
            path = channel_dir / filename
            path.write_text(make_draft(fact, channel), encoding="utf-8")
            print(f"Brouillon créé : {path.relative_to(ROOT)}")
            total += 1

    print(f"\nTerminé : {total} brouillons créés dans le dossier output/.")
    print("Aucune vidéo n'a été publiée ni mise en ligne.")


if __name__ == "__main__":
    main()
