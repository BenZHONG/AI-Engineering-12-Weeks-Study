# Add project root directory
import sys
from pathlib import Path


def init_project() -> None:
    PROJECT_ROOT = Path.cwd()
    # print(PROJECT_ROOT)

    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))


if __name__ == "__main__":
    init_project()
