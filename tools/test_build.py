import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from build import build
from pack_catalog import read_catalog, validate_payload


class CatalogTests(unittest.TestCase):
    def test_candidate(self):
        repository = Path(__file__).resolve().parents[1]
        packs = read_catalog((repository / "catalog.v1.json").read_bytes())
        titles = json.loads((repository / "series-titles.json").read_text())
        self.assertEqual(set(titles), set(packs))
        records = []
        for pack in packs.values():
            raw = (repository / pack.asset).read_bytes()
            validate_payload(pack, raw)
            records.extend(json.loads(raw)["records"])
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build({"format": "kitchen-index-seed-v1", "records": records}, titles, root)
            for pack in packs.values():
                self.assertEqual((root / pack.asset).read_bytes(), (repository / pack.asset).read_bytes())

    def test_additive_revision_and_rejection(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            record = {"episode": 1, "episode_ids": {"tvdb": "101"}, "season": 1,
                      "show_ids": {"tvdb": "10"}, "terms": ["Apple"], "title_key": "a" * 64}
            source = {"format": "kitchen-index-seed-v1", "records": [record]}
            titles = {"10": "Example"}
            manifest = root / "catalog.v1.json"
            build(source, titles, root)
            original = manifest.read_bytes()
            old = read_catalog(original)["10"]
            old_bytes = (root / old.asset).read_bytes()
            build(source, titles, root)
            self.assertEqual(original, manifest.read_bytes())
            record["terms"].append("Pear")
            build(source, titles, root)
            updated = manifest.read_bytes()
            new = read_catalog(updated)["10"]
            self.assertEqual(old.revision + 1, new.revision)
            self.assertNotEqual(old.asset, new.asset)
            self.assertEqual(old_bytes, (root / old.asset).read_bytes())
            validate_payload(old, old_bytes)
            validate_payload(new, (root / new.asset).read_bytes())
            record["terms"].pop(0)
            with self.assertRaises(ValueError):
                build(source, titles, root)
            self.assertEqual(updated, manifest.read_bytes())
            record["filepath"] = "/private/example.mkv"
            with self.assertRaises(ValueError):
                build(source, titles, root)
            self.assertEqual(updated, manifest.read_bytes())


if __name__ == "__main__":
    unittest.main()
