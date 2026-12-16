import copy
import gzip
import json
import unittest
from pathlib import Path
from filter import KEY, Index, filter_index

class Tests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads(Path("index.json").read_text(encoding="utf-8"))
    def test_catalog_and_round_trip(self):
        result, binary, total = filter_index(self.raw, "test/repo")
        entries = result["extensionList"]["extensions"]
        self.assertEqual(len(entries), total)
        self.assertTrue(all(s["language"] == "ja" for e in entries for s in e["sources"]))
        parsed = Index.FromString(gzip.decompress(binary))
        self.assertEqual(len(parsed.extensionList.extensions), total)
        for orig, decoded in zip(entries, parsed.extensionList.extensions):
            self.assertEqual(orig["resources"]["apkUrl"], decoded.resources.apkUrl)
            self.assertEqual([int(s["id"]) for s in orig["sources"]], [s.id for s in decoded.sources])
        self.assertEqual(parsed.signingKey, KEY)
    def test_mixed(self):
        raw = copy.deepcopy(self.raw)
        entries = raw["extensionList"]["extensions"]
        entries[0]["sources"].append({"language": "en"})
        result, _, total = filter_index(raw, "test/repo")
        self.assertEqual(len(result["extensionList"]["extensions"]), total - 1)
    def test_invalid_key(self):
        self.raw["signingKey"] = "changed"
        with self.assertRaises(ValueError):
            filter_index(self.raw, "test/repo")
    def test_shrink(self):
        with self.assertRaises(ValueError):
            filter_index(self.raw, "test/repo", minimum=100000)
