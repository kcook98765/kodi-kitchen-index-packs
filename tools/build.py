"""Build an additive hosted catalog from a reviewed, portable seed export."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import re


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def need(condition, error):
    if not condition:
        raise ValueError(error)


def fields(record):
    need(set(record) == {"episode", "episode_ids", "season", "show_ids", "terms", "title_key"},
         "Unexpected episode fields; use a sanitized seed export.")
    for key in ("episode_ids", "show_ids"):
        need(set(record[key]) == {"tvdb"} and re.fullmatch(r"[1-9][0-9]{0,12}", record[key]["tvdb"]),
             "A single numeric public TVDB ID is required.")
    terms = record["terms"]
    need(isinstance(terms, list) and terms and all(
        isinstance(term, str) and 0 < len(term) <= 120 and term.isprintable()
        and not re.search(r'://|[\\/]|(?:api[_ -]?key|password|token)\s*[=:]', term, re.I)
        for term in terms), "Invalid public dish term.")
    need(len(set(terms)) == len(terms), "Duplicate term.")
    need(re.fullmatch(r"[0-9a-f]{64}", record["title_key"])
         and type(record["season"]) is int and record["season"] >= 0
         and type(record["episode"]) is int and record["episode"] >= 0, "Invalid episode slot.")
    return record["episode_ids"]["tvdb"]


def build(source, titles, root):
    from pack_catalog import read_catalog, validate_payload
    need(set(source) == {"format", "records"} and source["format"] == "kitchen-index-seed-v1",
         "Invalid seed export.")
    catalog = root / "catalog.v1.json"
    old = read_catalog(catalog.read_bytes()) if catalog.exists() else {}
    grouped = {}
    episode_owners = set()
    for row in source["records"]:
        episode = fields(row)
        need(episode not in episode_owners, "Duplicate TVDB episode.")
        episode_owners.add(episode)
        grouped.setdefault(row["show_ids"]["tvdb"], {})[episode] = row
    need(set(grouped) == set(titles) and set(old) <= set(grouped), "Missing titles or existing series.")
    items, assets = [], {}
    for series, rows in grouped.items():
        prior = old.get(series)
        if prior:
            prior_raw = (root / prior.asset).read_bytes()
            validate_payload(prior, prior_raw)
            for row in json.loads(prior_raw)["records"]:
                episode = fields(row)
                need(episode in rows and {k:v for k,v in row.items() if k != "terms"} ==
                     {k:v for k,v in rows[episode].items() if k != "terms"}
                     and set(row["terms"]) <= set(rows[episode]["terms"]),
                     "Non-additive episode update: " + episode)
        records = sorted(rows.values(), key=lambda row: (row["season"], row["episode"], row["episode_ids"]["tvdb"]))
        payload = encoded({"format": "kitchen-index-seed-v1", "records":
                           [dict(row, terms=sorted(row["terms"])) for row in records]})
        digest = sha256(payload).hexdigest()
        asset = "tvdb-{}-{}.json".format(series, digest[:16])
        if (root / asset).exists():
            need((root / asset).read_bytes() == payload, "Immutable asset mismatch: " + asset)
        item = dict(series_ids={"tvdb": series}, title=titles[series],
                    revision=1 if not prior else prior.revision + int(digest != prior.digest),
                    asset=asset, sha256=digest, bytes=len(payload), episode_count=len(records))
        items.append(item)
        assets[series] = payload
    raw_catalog = encoded({"format": "kitchen-index-catalog-v1", "packs":
                           sorted(items, key=lambda item: (item["title"].casefold(), item["asset"]))})
    new = read_catalog(raw_catalog)
    for series, pack in new.items():
        validate_payload(pack, assets[series])
    for series, pack in new.items():
        path = root / pack.asset
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(assets[series])
    if not catalog.exists() or catalog.read_bytes() != raw_catalog:
        temp = catalog.with_suffix(".tmp")
        with temp.open("xb") as stream:
            stream.write(raw_catalog)
        temp.replace(catalog)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    for arg in ("seed", "titles", "repository"):
        args.add_argument(arg, type=Path)
    options = args.parse_args()
    build(json.loads(options.seed.read_text(encoding="utf-8")),
          json.loads(options.titles.read_text(encoding="utf-8")), options.repository)
