import base64
import hashlib
import importlib.util
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_preview_image.py"
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4"
                         "z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC")


class PreviewImage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("verify_preview_image", SCRIPT)
        cls.verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.verifier)

    def test_exact_fixture_bytes_only(self):
        trusted = {hashlib.sha256(PIXEL).hexdigest(): "assembled"}
        self.assertEqual(self.verifier.identify(io.BytesIO(PIXEL), trusted), "assembled")
        for changed in (b"", PIXEL[:-1], PIXEL + b"x"):
            self.assertIsNone(self.verifier.identify(io.BytesIO(changed), trusted))

    def test_limits_input_size(self):
        source = MagicMock()
        source.read.return_value = bytes(221148)
        self.assertIsNone(self.verifier.identify(source, {}))
        source.read.assert_called_once_with(221148)

    def test_short_reads_require_eof_before_approval(self):
        trusted = {hashlib.sha256(PIXEL).hexdigest(): "assembled"}
        for pieces, label in (([PIXEL, b"x", b""], None), ([PIXEL, None], None),
                              ([PIXEL, BlockingIOError()], None),
                              ([PIXEL[:7], PIXEL[7:], b""], "assembled")):
            source = MagicMock()
            source.read.side_effect = pieces
            self.assertEqual(self.verifier.identify(source, trusted), label)

    def test_cli_handles_unknown_bytes_and_rejects_path_arguments(self):
        for args, data in (([], b""), ([], b"fictional-private-content"),
                           (["Z:/private-sample.png"], PIXEL),
                           (["//example.invalid/share/private-sample.png"], b"")):
            result = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args],
                                    input=data, capture_output=True)
            self.assertEqual((result.returncode, result.stdout.splitlines(), result.stderr),
                             (1, [b"unverified"], b""))

    def test_detached_and_closed_stdin(self):
        for setup in ("sys.stdin = None", "sys.stdin.close()", "sys.stdin = io.StringIO('text')"):
            invocation = ("import io,sys,runpy; program=sys.argv[1]; sys.argv=[program]; "
                          + setup + "; runpy.run_path(program,run_name='__main__')")
            result = subprocess.run([sys.executable, "-I", "-B", "-c", invocation, str(SCRIPT)],
                                    input=b"", capture_output=True)
            self.assertEqual((result.returncode, result.stdout.splitlines(), result.stderr),
                             (1, [b"unverified"], b""))

    def test_original_gallery_files_through_cli(self):
        gallery = SCRIPT.parent.parent / "gui" / "help"
        if not gallery.exists() and os.environ.get("BOW_PREVIEW_IMAGES_REQUIRED") != "1":
            self.skipTest("Original screenshots are included in the gallery revision")
        for label in ("assembled", "gauges", "cleanup"):
            with (gallery / (label + ".png")).open("rb") as local_file:
                result = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT)],
                                        stdin=local_file, capture_output=True)
            self.assertEqual((result.returncode, result.stdout.splitlines(), result.stderr),
                             (0, [label.encode("ascii")], b""))


if __name__ == "__main__":
    unittest.main()
