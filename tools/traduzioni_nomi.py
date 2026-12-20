"""Write the names of names.py into strings.json and the translations."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).parents[1] / "custom_components" / "intouch2_spa"
sys.path.insert(0, str(ROOT.parents[1]))

from custom_components.intouch2_spa.names import PLATFORMS, TEXTS  # noqa: E402

for path, lang in (
    (ROOT / "strings.json", 0),
    (ROOT / "translations" / "en.json", 0),
    (ROOT / "translations" / "it.json", 1),
):
    data = json.loads(path.read_text(encoding="utf-8"))
    for key, platforms in PLATFORMS.items():
        for platform in platforms:
            data["entity"].setdefault(platform, {})[key] = {"name": TEXTS[key][lang]}
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
