from __future__ import annotations

import sys
from pathlib import Path

# Ensure the project root is on sys.path for direct `python main.py` usage
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from qa_overflow_report.__main__ import main

if __name__ == "__main__":
    main()
