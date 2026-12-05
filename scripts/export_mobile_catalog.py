"""Bundle only authored curriculum for the offline companion; never load the learner DB."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.curriculum import LESSONS, public_lesson
from backend.study_plan import PATHS, build_plan

catalog = {"version": 1, "paths": PATHS, "specialization": build_plan(set(), set())["specialization"],
           "lessons": [{**public_lesson(item), "prediction_answer": item["answer"],
                        **({"activity": item["activity"]} if item["kind"] == "activity" else {})} for item in LESSONS]}
target = ROOT / "src" / "mobile" / "catalog.json"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), "utf-8")
print(f"Bundled {len(LESSONS)} authored lessons. No learner records or credentials included.")
