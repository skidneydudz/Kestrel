"""DudZ | Offline client tests. No model download."""
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import dudz_kestrel as k


class Client(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.path = self.root / "DudZ-Kestrel-Fast.kz"
        p = patch.dict(k.MODELS, Fast=(3, hashlib.sha256(b"abc").hexdigest()))
        p.start()
        self.addCleanup(p.stop)

    def fetch(self, data):
        stream = io.BytesIO(data)
        stream.geturl = lambda: "https://huggingface.co/file"
        with patch.object(k.urllib.request, "urlopen", return_value=stream) as get:
            result = k.load_from_hub("Fast", self.root, download=True)
            self.assertEqual(get.call_count, 1)
            self.assertIn(k.REVISION + "/" + self.path.name, get.call_args.args[0])
            return result

    def test_fetch_and_reuse(self):
        self.assertEqual(self.fetch(b"abc"), self.path)
        with patch.object(k.urllib.request, "urlopen", side_effect=AssertionError):
            self.assertEqual(k.load_from_hub("Fast", self.root, download=True), self.path)

    def test_invalid_download(self):
        for data in (b"ab", b"abcd", b"bad"):
            with self.assertRaises(ValueError):
                self.fetch(data)
            self.assertFalse(self.path.exists())

    def test_no_overwrite(self):
        self.path.write_bytes(b"bad")
        with self.assertRaises(ValueError):
            k.load_from_hub("Fast", self.root, download=True)
        self.assertEqual(self.path.read_bytes(), b"bad")

    def test_offline_missing(self):
        with self.assertRaises(FileNotFoundError):
            k.load_from_hub("Fast", self.root)

    def test_native_arguments(self):
        for system, flag in (("linux", "--check-only"), ("win32", "-CheckOnly")):
            args = k.command(system, self.root, self.path, "Fast", 8123, True)
            self.assertIn(flag, args)
            self.assertIn("8123", args)

    def test_osmium_resolves_one_model_without_executing_code(self):
        for layout, suffix in (("OsmiumQuick", "Quick"), ("OsmiumCompact", "Compact")):
            stream = io.BytesIO(b"abc")
            stream.geturl = lambda: "https://example.org/redirect"
            with patch.dict(k.MODELS, {layout: k.MODELS["Fast"]}), \
                    patch.object(k.urllib.request, "urlopen", return_value=stream) as get, \
                    patch.object(k.subprocess, "call", side_effect=AssertionError):
                path = k.load_from_hub(layout, self.root, download=True)
                self.assertEqual(path.name, f"Kestrel-{suffix}.dosm")
                self.assertEqual(get.call_args.args[0], f"https://huggingface.co/{k.OSMIUM_REPO}/resolve/{k.OSMIUM_REVISION}/{path.name}")
                self.assertEqual(path.read_bytes(), b"abc")

    def test_osmium_platform_and_profile(self):
        for layout, profile in (("OsmiumQuick", "quick"), ("OsmiumCompact", "combined")):
            args = k.command("win32", self.root, self.path, layout, 8055, True)
            self.assertEqual(args[-7:], ["--profile", profile, "--model", str(self.path), "--port", "8055", "--check-only"])
            self.assertIn("-I", args)
            for platform in ("linux", "darwin"):
                with self.assertRaises(ValueError):
                    k.command(platform, self.root, self.path, layout, 8055, True)

    def test_archive_is_separate_and_never_executed(self):
        stream = io.BytesIO(b"abc")
        stream.geturl = lambda: "https://example.org/redirect"
        item = ("Kestrel-Osmium-Windows-x64.zip", *k.MODELS["Fast"])
        with patch.object(k.sys, "platform", "win32"), \
                patch.dict(k.RUNTIMES, {"osmium-windows": item}), \
                patch.object(k.urllib.request, "urlopen", return_value=stream) as get, \
                patch.object(k.subprocess, "call", side_effect=AssertionError):
            path = k.fetch_runtime("OsmiumQuick", self.root)
            self.assertEqual(get.call_args.args[0], f"https://huggingface.co/{k.OSMIUM_REPO}/resolve/{k.OSMIUM_REVISION}/{item[0]}")
            self.assertEqual(path.read_bytes(), b"abc")

    def test_rejects_unsafe_redirect_and_partial_output(self):
        stream = io.BytesIO(b"abc")
        stream.geturl = lambda: "http://example.org/unsafe"
        with patch.object(k.urllib.request, "urlopen", return_value=stream):
            with self.assertRaises(ValueError):
                k.load_from_hub("Fast", self.root, download=True)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_rejects_unknown_layout(self):
        with self.assertRaises(ValueError):
            k.load_from_hub("../new", self.root, download=True)

    def test_rejects_changed_launcher(self):
        self.path.write_bytes(b"abc")
        (self.root / "Start-Kestrel.ps1").write_bytes(b"modified")
        args = ["client", "Fast", "--models", str(self.root), "--runtime", str(self.root)]
        with patch.object(k.sys, "platform", "win32"), patch.object(k.sys, "argv", args), \
                patch.object(k.subprocess, "call", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                k.main()


if __name__ == "__main__":
    unittest.main()
