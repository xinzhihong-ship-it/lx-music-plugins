"""Offline fixtures. No token, repository or network required."""
import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError

from downloads import settled, sync, TAG
from market import add_downloads, Bad


class Counts(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "packages").mkdir()
        self.history, self.files = {}, {}
        self.uploads, self.there, self.deleted = 0, True, []

    def api(self, url, data=None, method=None):
        if method == "DELETE":
            name = next(n for n, a in self.files.items() if url.endswith("/assets/" + str(a["id"])))
            self.deleted.append(name)
            del self.files[name]
            return None
        if isinstance(data, dict):
            self.assertEqual((data["tag_name"], self.there), (TAG, False))
            self.there = True
            return {"tag_name": TAG, "id": 12, "draft": False}
        if data is not None:
            self.uploads += 1
            name = url.split("?name=")[1]
            self.files[name] = dict(name=name, id=self.uploads, state="uploaded", download_count=0,
                                    digest="sha256:" + hashlib.sha256(data).hexdigest())
            return self.files[name]
        if url.endswith("/tags/" + TAG):
            if not self.there:
                raise HTTPError(url, 404, "Not Found", {}, io.BytesIO())
            return {"tag_name": TAG, "id": 12, "draft": False}
        self.assertIn("/12/assets?per_page=100&page=", url)
        offset = 100 * (int(url.rsplit("=", 1)[1]) - 1)
        return list(self.files.values())[offset:offset + 100]

    def build(self, day, data=b"v1"):
        path = f"packages/{data.decode()}.lxplugin"
        (self.root / path).write_bytes(data)
        item = dict(id="user.test", file=path, sha256=hashlib.sha256(data).hexdigest())
        sync([item], self.history, day, "owner/repo", self.api, self.root)
        self.assertIn("/releases/download/market-packages/", item["file"])
        return item

    def packages(self):
        return sorted(p.stem for p in (self.root / "packages").iterdir())

    def test_all_versions_together(self):
        self.there = False
        self.assertEqual(self.build(100)["downloads"], 0)
        first = next(iter(self.files.values()))
        first["download_count"] = 15
        self.assertEqual(self.build(100)["downloads_7d"], 15)
        self.assertEqual(self.build(101, b"v2")["downloads"], 15)
        # Whoever still has the list of an hour ago gets the old version, and is counted.
        self.assertEqual((self.packages(), self.deleted), (["v1", "v2"], []))
        first["download_count"] += 1
        last = list(self.files.values())[-1]
        last["download_count"] = 9
        item = self.build(107, b"v2")
        self.assertEqual((item["downloads"], item["downloads_7d"]), (25, 10))
        self.assertEqual((self.packages(), self.deleted), (["v2"], [first["name"]]))
        self.assertEqual(self.build(108, b"v2")["downloads"], 25)
        self.assertNotIn("downloads_7d", self.build(109, b"v2"))
        self.assertEqual((self.uploads, list(self.files)), (2, [last["name"]]))
        self.assertEqual(self.history[""], {"replaced": {}})

    def test_only_what_was_replaced_goes(self):
        self.build(100)
        self.files["other.zip"] = dict(name="other.zip", id=99, state="uploaded", download_count=3)
        (self.root / "packages/README.md").write_text("x")
        for day in (100, 103, 110):
            self.build(day)
        self.assertEqual((self.deleted, self.packages()), ([], ["README", "v1"]))
        # A version that comes back is not old any more.
        self.build(111, b"v2")
        (self.root / "packages/v2.lxplugin").unlink()
        self.build(111)
        self.build(113)
        self.assertEqual(self.packages(), ["README", "v1"])
        self.assertEqual(len(self.files), 2)

    def test_two_plugins_in_one_package(self):
        data = b"both"
        (self.root / "packages/both.lxplugin").write_bytes(data)
        items = [dict(id=i, file="packages/both.lxplugin", sha256=hashlib.sha256(data).hexdigest()) for i in ("user.a", "user.b")]
        sync(items, self.history, 100, "owner/repo", self.api, self.root)
        self.assertEqual((self.uploads, items[0]["file"]), (1, items[1]["file"]))

    def test_broken_upload_is_made_again(self):
        name = hashlib.sha256(b"v1").hexdigest() + ".lxplugin"
        self.files[name] = dict(name=name, id=77, state="starter", download_count=0, digest=None)
        self.assertEqual(self.build(100)["downloads"], 0)
        self.assertEqual((self.deleted, self.files[name]["state"]), ([name], "uploaded"))

    def test_no_baseline_and_digest(self):
        self.files = {str(i): {"name": str(i), "state": "uploaded"} for i in range(100)}
        item = self.build(100)
        asset = self.files[item["file"].split("/")[-1]]
        asset["download_count"] = 8
        self.history.clear()
        self.assertNotIn("downloads_7d", self.build(101))
        self.assertEqual(self.uploads, 1)
        asset["digest"] = "sha256:" + "0" * 64
        with self.assertRaises(ValueError):
            self.build(102)

    def test_bad_counts(self):
        for bad in ({"downloads": -1}, {"downloads": True}, {"downloads": 2**53},
                    {"downloads": 4, "downloads_7d": 5}):
            with self.assertRaises(Bad):
                add_downloads({"user.test": {}}, {"user.test": bad})

    def test_the_time_moves_with_the_list(self):
        old = {"made": 5, "plugins": [1]}
        self.assertEqual(settled({"made": 9, "plugins": [1]}, old)["made"], 5)
        self.assertEqual(settled({"made": 9, "plugins": [2]}, old)["made"], 9)
        self.assertEqual(settled({"made": 9, "plugins": [2]}, {})["made"], 9)
        self.assertGreater(settled({"made": 5, "plugins": [2]}, old)["made"], 5)


if __name__ == "__main__":
    unittest.main()
