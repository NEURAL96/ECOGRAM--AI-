import os
import tempfile
import unittest
from pathlib import Path

from settings import load_dotenv, save_app_password


class AppPasswordSetupTests(unittest.TestCase):
    def test_password_is_saved_and_loaded_without_replacing_other_settings(self):
        original_password = os.environ.pop("ECOGRAM_APP_PASSWORD", None)
        try:
            with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
                env_file = Path(directory) / ".env"
                env_file.write_text("ECOGRAM_AI_PROVIDER=ollama\n", encoding="utf-8")

                save_app_password("a private password", env_file)
                self.assertIn(
                    "ECOGRAM_AI_PROVIDER=ollama",
                    env_file.read_text(encoding="utf-8"),
                )
                os.environ.pop("ECOGRAM_APP_PASSWORD", None)
                load_dotenv(env_file)
                self.assertEqual(os.environ["ECOGRAM_APP_PASSWORD"], "a private password")
        finally:
            os.environ.pop("ECOGRAM_APP_PASSWORD", None)
            if original_password is not None:
                os.environ["ECOGRAM_APP_PASSWORD"] = original_password

    def test_rejects_short_or_placeholder_passwords(self):
        with self.assertRaises(ValueError):
            save_app_password("short")
        with self.assertRaises(ValueError):
            save_app_password("change-this-password")


if __name__ == "__main__":
    unittest.main()
