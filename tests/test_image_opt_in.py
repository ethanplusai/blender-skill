"""Run with Python 3.11+ and stdlib only, without credentials, models or network."""
import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

IMAGE = Path(__file__).resolve().parents[1] / "skills" / "blender" / "scripts" / "image"
with patch.object(sys, "path", [str(IMAGE), *sys.path]), patch.dict(sys.modules, {"PIL": Mock()}):
    import doctor
    import generate


class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(generate, "is_apple_silicon", return_value=True))
        self.login = self.enterContext(patch.object(generate, "codex_logged_in_with_chatgpt", return_value=False))
        self.preflight = self.enterContext(patch.object(generate, "check_environment"))
        self.install = self.enterContext(patch.object(generate, "ensure_mflux"))
        self.key = self.enterContext(patch.object(generate.keychain, "get_key"))
        self.backend = self.enterContext(patch.object(generate, "get_backend"))
        self.run_plans = self.enterContext(patch.object(generate, "run_plans"))

    def invoke(self, *args):
        argv = ["generate.py", "fog", "--out", "fog.png", "--size", "800x480", "--no-style", *args]
        with patch.object(sys, "argv", argv):
            generate.main()

    def assert_no_generation(self):
        for step in self.preflight, self.install, self.key, self.backend, self.run_plans:
            step.assert_not_called()

    def test_auto_never_uses_local_on_signed_out_apple_silicon(self):
        with self.assertRaisesRegex(SystemExit, "codex login"):
            self.invoke()
        self.assert_no_generation()

    def test_auto_uses_signed_in_codex(self):
        self.login.return_value = True
        self.invoke()
        self.assertEqual(self.backend.call_args.args, ("codex",))
        self.install.assert_not_called()
        self.key.assert_not_called()

    def test_local_requires_permission_before_install_or_loading(self):
        with self.assertRaisesRegex(SystemExit, "7 GB.*--allow-model-download"):
            self.invoke("--backend", "local")
        self.assert_no_generation()

    def test_permission_requires_explicit_backend(self):
        with self.assertRaisesRegex(SystemExit, "requires --backend local"):
            self.invoke("--allow-model-download")
        self.assert_no_generation()

    def test_shortened_permission_flag_does_not_count(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.invoke("--backend", "local", "--allow")
        self.assert_no_generation()

    def test_explicit_local_still_works(self):
        self.invoke("--backend", "local", "--allow-model-download")
        self.install.assert_called_once_with()
        self.assertEqual(self.backend.call_args.args, ("local",))
        self.run_plans.assert_called_once()
        self.login.assert_not_called()

    def test_explicit_hosted_uses_only_its_own_key(self):
        self.invoke("--backend", "openai")
        self.key.assert_called_once_with("openai")
        self.assertEqual(self.backend.call_args.args, ("openai",))
        self.login.assert_not_called()
        self.install.assert_not_called()

    def test_local_dry_run_stays_available_without_permission(self):
        with redirect_stdout(io.StringIO()) as output:
            self.invoke("--backend", "local", "--dry-run")
        self.assertIn("[dry-run]", output.getvalue())
        self.assert_no_generation()

    def test_doctor_reports_no_fallback_after_sign_out(self):
        with (
            patch.object(doctor.shutil, "which", return_value=None),
            patch.object(doctor, "_model_cached", return_value=True),
            patch.object(doctor, "_total_ram_bytes", return_value=None),
            patch.object(doctor, "_free_disk_bytes", return_value=None),
        ):
            rows = doctor.gather_findings()
        default = next(item for item in rows if item[0] == "default backend")
        self.assertEqual(default[1:3], (doctor.WARN, "auto unavailable"))
        self.assertIn("--allow-model-download", default[3])


if __name__ == "__main__":
    unittest.main()
