from pathlib import Path

import requests
from plantuml import PlantUML

ROOT = Path(__file__).resolve().parent.parent
PUML_DIR = ROOT / "docs" / "diagrams"
OUTPUT_DIR = ROOT / "docs" / "images"

PLANTUML_SERVER = "https://www.plantuml.com/plantuml/png/"

def render_diagrams():
    if not PUML_DIR.exists():
        raise FileNotFoundError(f"Dossier PlantUML introuvable: {PUML_DIR}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    client = PlantUML(url=PLANTUML_SERVER)
    generated = []

    for puml_file in PUML_DIR.glob("*.puml"):
        output_file = OUTPUT_DIR / (puml_file.stem + ".png")
        diagram_text = puml_file.read_text(encoding="utf-8")
        url = client.get_url(diagram_text)
        response = requests.get(url, timeout=30)
        if response.status_code != 200:
            raise RuntimeError(
                f"Echec de la génération pour {puml_file.name}: HTTP {response.status_code} (URL: {url})"
            )
        output_file.write_bytes(response.content)
        generated.append(output_file)

    return generated


def main():
    generated = render_diagrams()
    for path in generated:
        print(f"Diagramme généré: {path}")


if __name__ == "__main__":
    main()
