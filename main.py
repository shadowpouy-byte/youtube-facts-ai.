import json
from pathlib import Path

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"

CHANNELS = [
    {"name": "Faits Incroyables", "tone": "dynamique, mystérieux et accessible", "seconds": 45},
    {"name": "Le Saviez-Vous", "tone": "curieux, clair et surprenant", "seconds": 60},
]


def load_facts():
    with (ROOT / "facts.json").open(encoding="utf-8") as file:
        return json.load(file)


def make_script(fact, channel):
    detail = fact["fact"]
    return f"""# {fact["title"]}

Chaîne : {channel["name"]}
Durée visée : environ {channel["seconds"]} secondes
Ton : {channel["tone"]}

## Voix off

Tu savais que {detail}

C'est le genre de fait qui montre à quel point le monde peut être étonnant.
Et toi, tu connaissais déjà ce fait ?

## Plan des scènes

1. Accroche visuelle liée à : {fact["title"]}
2. Illustration ou animation qui explique le fait.
3. Afficher le fait essentiel à l'écran.
4. Écran final : « Abonne-toi pour découvrir d'autres faits ! »

## Source à vérifier

{fact.get("source", "Source à vérifier")}

IMPORTANT : vérifie l'information et remplace la source par un lien fiable avant publication.
"""


def main():
    OUTPUT.mkdir(exist_ok=True)
    for channel in CHANNELS:
        for index, fact in enumerate(load_facts(), start=1):
            safe_name = "".join(c.lower() if c.isalnum() else "-" for c in fact["title"]).strip("-")
            filename = f'{channel["name"].lower().replace(" ", "-")}-{index}-{safe_name}.md'
            path = OUTPUT / filename
            path.write_text(make_script(fact, channel), encoding="utf-8")
            print(f"Draft created: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
