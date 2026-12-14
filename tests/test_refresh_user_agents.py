import io
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import fetch_off, fetch_usda_pantry, refresh_recipe_images, refresh_wikibooks_recipes


ROOT = Path(__file__).resolve().parents[1]
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
EXPECTED = f"MealMapper/{VERSION} (https://github.com/teopaleface/Meal-Mapper)"


def response():
    stream = io.BytesIO(b"{}")
    stream.status = 200
    return stream


class RefreshUserAgentTests(unittest.TestCase):
    def test_open_food_facts_header(self):
        with patch.object(fetch_off.urllib.request, "urlopen", return_value=response()) as opened:
            fetch_off.get_json(fetch_off.SEARCH_URL, fetch_off.RateLimiter(0))
        self.assertEqual(opened.call_args.args[0].get_header("User-agent"), EXPECTED)

    def test_usda_header(self):
        with patch.dict(fetch_usda_pantry.os.environ, {"USDA_FDC_API_KEY": "synthetic-test-key"}):
            with patch.object(fetch_usda_pantry, "urlopen", return_value=response()) as opened:
                fetch_usda_pantry.request("foods/search", {})
        self.assertEqual(opened.call_args.args[0].get_header("User-agent"), EXPECTED)

    def test_wikibooks_default_and_override(self):
        for agent, expected in [
            (refresh_wikibooks_recipes.DEFAULT_USER_AGENT, EXPECTED),
            ("CustomFixture/2", "CustomFixture/2"),
        ]:
            with self.subTest(expected=expected):
                with patch.object(refresh_wikibooks_recipes.urllib.request, "urlopen",
                                  return_value=response()) as opened:
                    refresh_wikibooks_recipes.api_get({}, user_agent=agent)
                self.assertEqual(opened.call_args.args[0].get_header("User-agent"), expected)

    def test_recipe_image_api_header(self):
        with patch.object(refresh_recipe_images, "open_request", return_value=response()) as opened:
            refresh_recipe_images.api_get({})
        self.assertEqual(opened.call_args.args[0].get_header("User-agent"), EXPECTED)
