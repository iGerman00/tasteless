"""Put the published word lists in place of freshly built ones, so later steps can be checked against the page.

Usage: python -m tasteless.published_lists 2024|2026
"""

import shutil
import sys

from tasteless.paths import REPO, WORK

FILES = {"2024": ("lists_2024.json", "page.json"), "2026": ("words_2026.json", "new26.json")}

if __name__ == "__main__":
    source, target = FILES[sys.argv[1]]
    shutil.copy(REPO / "results" / source, WORK / "out" / target)
