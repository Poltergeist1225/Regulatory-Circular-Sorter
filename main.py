import os
import importlib
import json

from transformers import pipeline

# ============================================================
# CONFIG
# ============================================================

CONNECTORS_DIR = "connectors"

CYBER_LABELS = [
    "direct cybersecurity regulation",
    "digital systems or payment infrastructure regulation",
    "operational or financial regulation"
]

# ============================================================
# INIT: ZERO-SHOT CLASSIFIER
# ============================================================

print("[INIT] Loading zero-shot classifier (BART-MNLI)...")

cyber_classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli"
)

print("[INIT] Classifier loaded\n")

# ============================================================
# CYBER RELEVANCE CHECK
# ============================================================

def is_cyber_relevant(title: str):
    result = cyber_classifier(
        title,
        CYBER_LABELS,
        hypothesis_template="This regulation is about {}."
    )

    scores = dict(zip(result["labels"], result["scores"]))

    direct = scores.get("direct cybersecurity regulation", 0.0)
    digital = scores.get(
        "digital systems or payment infrastructure regulation", 0.0
    )

    is_cyber = (direct + digital) > 0.5
    confidence = max(direct, digital)

    return is_cyber, round(confidence, 3)

# ============================================================
# PROCESS ONE REGULATOR
# ============================================================

def process_regulator(connector_module_name: str):
    print(f"\n=== PROCESSING REGULATOR: {connector_module_name.upper()} ===")

    module = importlib.import_module(f"{CONNECTORS_DIR}.{connector_module_name}")

    # Convention: <REGULATOR>Connector
    class_name = f"{connector_module_name.upper()}Connector"
    connector_class = getattr(module, class_name)

    connector = connector_class()
    new_circulars = connector.fetch_new_circulars()

    if not new_circulars:
        print("[INFO] No new circulars found")
        return

    output_file = f"{connector_module_name}_circulars.json"

    try:
        with open(output_file, "r", encoding="utf-8") as f:
            stored = json.load(f)
    except FileNotFoundError:
        stored = []

    for circular in new_circulars:
        title = circular.get("title", "").strip()
        if not title:
            continue

        is_cyber, score = is_cyber_relevant(title)

        if not is_cyber:
            continue

        circular["cyber_score"] = score
        stored.append(circular)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(stored, f, indent=2, ensure_ascii=False)

    print(f"[SUCCESS] Saved results to {output_file}")

# ============================================================
# MAIN
# ============================================================

def main():
    for file in os.listdir(CONNECTORS_DIR):
        if not file.endswith(".py"):
            continue
        if file.startswith("_"):
            continue

        module_name = file.replace(".py", "")
        process_regulator(module_name)

if __name__ == "__main__":
    main()
