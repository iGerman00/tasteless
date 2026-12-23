"""Where downloads and intermediate files live. Set TASTELESS_WORK to move them off this disk."""

import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORK = Path(os.environ.get("TASTELESS_WORK", REPO / "work")).resolve()
ROOT = str(WORK) + "/"
for name in ("ds/web", "ds/tar", "ds/lrc", "ds/sp", "ds/spm", "ds/kg1", "ds/n1", "ds/n2", "ds/n3", "human", "suno", "slop", "out"):
    (WORK / name).mkdir(parents=True, exist_ok=True)
