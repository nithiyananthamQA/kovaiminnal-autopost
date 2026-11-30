"""owner 30 Nov: the power-cut pages store pictures and reels in their own R2 storage (workers/media), not Cloudinary; a daily clean-up deletes
what is older than a month and keeps it under 4 GB. Kovai / Chennai (no MEDIA_* secrets) stay exactly as they were. No network."""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
for d in ("poster", "research_free"):
    sys.path.insert(0, str(ROOT / d))
import collect      # noqa: E402
import mediahost      # noqa: E402
import post      # noqa: E402

ON = {"MEDIA_URL": "https://m.example/", "MEDIA_KEY": "k", "GITHUB_REPOSITORY": "o/salemminnal-autopost"}


class Storage(unittest.TestCase):
    def setUp(self):
        self.f = Path(tempfile.mkdtemp()) / "RN-1_reel.mp4"
        self.f.write_bytes(b"video")
        p = mock.patch.object(mediahost.time, "sleep")
        p.start()
        self.addCleanup(p.stop)

    def env(self, on):
        return mock.patch.dict(os.environ, ON if on else {"MEDIA_URL": "", "MEDIA_KEY": ""})

    def test_link(self):
        with self.env(True), mock.patch.object(mediahost.requests, "put", return_value=mock.Mock(status_code=201)) as put:
            link = post.upload(self.f, "video")
        self.assertRegex(link, r"^https://m\.example/salemminnal/\d{8}/[0-9a-f]{16}\.mp4$")
        self.assertEqual(put.call_args[1]["headers"], {"Authorization": "Bearer k"})

    def test_without_the_secrets_cloudinary_as_before(self):
        r = mock.Mock()
        r.json.return_value = {"secure_url": "https://res.cloudinary.com/x.mp4"}
        with self.env(False), mock.patch.object(mediahost.requests, "put") as put, mock.patch.object(post.requests, "post", return_value=r):
            self.assertEqual(post.upload(self.f, "video"), "https://res.cloudinary.com/x.mp4")
        put.assert_not_called()

    def test_failing_storage_falls_back_to_cloudinary(self):
        r = mock.Mock()
        r.json.return_value = {"secure_url": "https://res.cloudinary.com/x.mp4"}
        with self.env(True), mock.patch.object(mediahost.requests, "put", return_value=mock.Mock(status_code=500)) as put, \
                mock.patch.object(post.requests, "post", return_value=r), mock.patch.object(post, "CLOUD", "c"), mock.patch.object(post, "PRESET", "p"):
            self.assertEqual(post.upload(self.f, "video"), "https://res.cloudinary.com/x.mp4")
        self.assertEqual(put.call_count, 3)

    def test_failing_storage_without_cloudinary_is_an_error(self):
        with self.env(True), mock.patch.object(mediahost.requests, "put", return_value=mock.Mock(status_code=403)) as put, \
                mock.patch.object(post, "CLOUD", ""), self.assertRaises(RuntimeError) as e:
            post.upload(self.f, "video")
        self.assertEqual(put.call_count, 1)      # a wrong key is not tried again
        self.assertNotIn("Bearer", str(e.exception))

    def test_pictures(self):
        with self.env(True), mock.patch.object(mediahost.requests, "put", return_value=mock.Mock(status_code=201)):
            self.assertTrue(collect._upload_image(b"jpg").endswith(".jpg"))

    def test_setup_needs_no_cloudinary(self):
        with mock.patch.object(post, "BRIDGE_URL", "u"), mock.patch.object(post, "BRIDGE_KEY", "k"), mock.patch.object(post, "CLOUD", ""), \
                mock.patch.object(post, "PRESET", ""):
            with self.env(True):
                self.assertFalse(post.missing_setup())
            with self.env(False):
                self.assertTrue(post.missing_setup())

    @unittest.skipUnless(shutil.which("node") and (ROOT / "workers/media/test.mjs").exists(), "Kovai's own test (needs node)")
    def test_worker(self):
        r = subprocess.run(["node", str(ROOT / "workers/media/test.mjs")], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
