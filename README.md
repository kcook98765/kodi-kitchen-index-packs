# Kitchen Index food packs

Optional per-series packs for the [Kitchen Index Kodi add-on](https://github.com/kcook98765/kodi-kitchen-index). Packs associate cooking and food episodes with featured dish names. They contain no library files, playback links, recipe instructions, subtitles, or personal Kodi or Plex identifiers. Matching uses public TVDB show and episode identifiers and a fallback title fingerprint tied to the aired season and episode. This project is independent of Kodi, TVDB, and the series publishers.

The add-on can index local metadata without these packs. With hosted packs enabled, browse packs for Food series in your library and choose which to import. Local matching happens in the add-on; no library list is required by the catalog host. If you prefer a manual file import, download the JSON asset named for the series in the catalog. Do not import the catalog itself.

## Catalog and updates

`catalog.v1.json` lists the latest revision per TVDB series, with the content-addressed asset's name, SHA-256, exact byte length, and episode count. Pack revisions start at 1 and rise only when pack bytes change. Once served, keep old assets intact to allow clients that already read the previous catalog to finish downloading.

To add series, episodes, or dish names, start from a reviewed, sanitized **complete** seed export and update `series-titles.json` for new series. The builder does not read private evidence, Kodi libraries, or Plex. Public data review still matters: check each new association and only use short factual dish terms. No private exports, source evidence, transcripts, recipe text, credentials, or file paths belong in this repo.

Use the add-on source directory containing `pack_catalog.py` on the Python path, then run:

```sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=/path/to/checkout/plugin.video.kitchenindex
python3 tools/build.py /path/to/reviewed-seed.json series-titles.json .
python3 tools/test_build.py
git diff --stat
```

The builder rejects removed episodes or associations and validates every output with the add-on's actual catalog and hosted pack parser before changing the manifest. It writes new assets before atomically replacing the catalog. Publish the assets and catalog together. Breaking corrections need separate review; do not overwrite a historical asset or silently reuse a revision.
