import hashlib
from io import BytesIO
import unittest
from unittest.mock import patch

import update_formula as updater


class UpdateTest(unittest.TestCase):
    def setUp(self):
        text = updater.FORMULA.read_text()
        self.text = text.replace(updater.current(text) + ".tar.gz", "v0.3.7.tar.gz")
        self.release = dict(tag_name="v0.3.10", prerelease=False, draft=False)

    @patch("update_formula.urllib.request.urlopen")
    def test_upgrade(self, fetch):
        archive = b"\x1f\x8btest"
        fetch.return_value = BytesIO(archive)
        tag, digest = updater.discover(self.text, self.release)
        fetch.assert_called_once_with(updater.ARCHIVES + "v0.3.10.tar.gz", timeout=60)
        self.assertEqual(digest, hashlib.sha256(archive).hexdigest())
        updated = updater.candidate(self.text, tag, digest)
        self.assertEqual(updater.current(updated), "v0.3.10")
        self.assertIn(digest, updated)
        self.assertEqual(updater.PIN.sub("", updated),
                         updater.PIN.sub("", updater.REVISION.sub("", self.text)))

    def test_revision_only_applies_to_one_release(self):
        base = updater.REVISION.sub("", self.text)
        revised = base.replace("  head ", "  revision 2\n  head ")
        updated = updater.candidate(revised, "v0.4.1", "f" * 64)
        self.assertEqual(updated, updater.candidate(base, "v0.4.1", "f" * 64))
        self.assertNotIn("  revision ", updated)
        self.assertIn('license "GPL-2.0-or-later"', updated)
        self.assertIn('system "make", "install"', updated)

    @patch("update_formula.urllib.request.urlopen")
    def test_skip(self, fetch):
        for change in (dict(draft=True), dict(prerelease=True), dict(tag_name="v0.3.7"),
                       dict(tag_name="v0.3.6"), dict(tag_name="v1.0.0-beta")):
            self.assertIsNone(updater.discover(self.text, {**self.release, **change}))
        fetch.assert_not_called()

    def test_invalid_updates(self):
        for tag, digest in (("v0.3.7", "a"*64), ("v0.3.6", "b"*64),
                            ("v0.3.8", "invalid"), ("v0.4.0\nother", "c"*64)):
            with self.assertRaises(ValueError):
                updater.candidate(self.text, tag, digest)

    @patch("update_formula.urllib.request.urlopen", return_value=BytesIO(b"error"))
    def test_bad_download(self, _):
        with self.assertRaises(ValueError):
            updater.discover(self.text, self.release)
