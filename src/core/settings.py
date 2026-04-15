from pathlib import Path

# Get the project root directory (2 levels up from this file)
PROJECT_ROOT = Path(__file__).parent.parent.parent
COOKIES_PATH = str(PROJECT_ROOT / "cookies.json")
