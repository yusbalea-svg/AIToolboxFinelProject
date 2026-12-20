import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.environ["BASE_URL"]
TEST_USERNAME = os.getenv("TEST_USERNAME", "")
TEST_PASSWORD = os.getenv("TEST_PASSWORD", "")

DATA_DIR = Path(__file__).parent / "data"

HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
VIEWPORT = {"width": int(os.getenv("VIEWPORT_WIDTH", "1920")), "height": int(os.getenv("VIEWPORT_HEIGHT", "1080"))}

# Isolated Smart Pocket backend for tests that need a fresh database or a restart (category seeding).
# The backend source lives outside this repository; point to it in .env.
SMARTPOCKET_BACKEND_DIR = os.getenv("SMARTPOCKET_BACKEND_DIR", "")
SMARTPOCKET_BACKEND_PYTHON = os.getenv("SMARTPOCKET_BACKEND_PYTHON", "")
BACKEND_START_TIMEOUT_SECONDS = float(os.getenv("BACKEND_START_TIMEOUT_SECONDS", "30"))
