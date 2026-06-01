"""Selenium E2E runtime configuration."""

import os

FRONTEND_URL = os.getenv("E2E_BASE_URL", "http://localhost:5173")
API_URL = os.getenv("E2E_API_URL", "http://localhost:8000")
EXPLICIT_WAIT = int(os.getenv("SELENIUM_WAIT", "15"))
HEADLESS = os.getenv("SELENIUM_HEADLESS", "true").lower() in ("1", "true", "yes")
WINDOW_SIZE = (1280, 720)

DEMO_USER = "demo"
DEMO_PASS = "123456"

SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
