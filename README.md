# Kitchen Index food packs

Optional per-series packs for the [Kitchen Index Kodi add-on](https://github.com/kcook98765/kodi-kitchen-index). Packs associate cooking and food episodes with featured dish names. They contain no library files, playback links, recipe instructions, subtitles, or personal Kodi or Plex identifiers. Matching uses public TVDB show and episode identifiers and a fallback title fingerprint tied to the aired season and episode. This project is independent of Kodi, TVDB, and the series publishers.

The add-on can index local metadata without these packs. With hosted packs enabled, browse packs for Food series in your library and choose which to import. Local matching happens in the add-on; no library list is required by the catalog host. If you prefer a manual file import, download the JSON asset named for the series in the catalog. Do not import the catalog itself.

## Coverage snapshot

As of December 20, 2026, the published catalog covers **51 series**, **3,967 episodes**, and **10,433 episode-to-dish links**. This is a dated snapshot; see [the catalog](catalog.v1.json) for the latest pack inventory. Inclusion means at least one episode is indexed, not that the entire series is covered.

<details>
<summary>Covered series (A–Z)</summary>

- A Chef's Life
- Ainsley's Caribbean Kitchen
- America the Bountiful
- America's Test Kitchen
- Baking with Julia
- Chef Paul Prudhomme's Always Cooking!
- Chinese Food Made Easy
- Christopher Kimball’s Milk Street Television
- Cook's Country
- Destination Flavour Japan
- Destination Flavour Scandinavia
- Destination Flavour Singapore
- Fit to Eat
- Food Safari
- Food Trail: South Africa
- Jacques Pépin Heart & Soul
- Joanne Weir's Plates & Places
- Julia and Jacques: Cooking at Home
- Julia Child: Cooking with Master Chefs
- Kevin Belton's New Orleans Kitchen
- Kevin Belton’s Cookin’ Louisiana
- Kitchen Queens: New Orleans
- Korean Food Made Simple
- Les Stroud's Wild Harvest
- Lidia Celebrates America
- Lidia's Italy in America
- Lidia’s Kitchen
- Luke Nguyen's Vietnam
- Mary Berry’s Simple Comforts
- Mexico: One Plate at a Time with Rick Bayless
- My Greek Table with Diane Kochilas
- New Orleans Cooking With Kevin Belton
- New Scandinavian Cooking
- Nick Stellino: Storyteller in the Kitchen
- Pati’s Mexican Table
- Primal Grill
- Prue Leith's Cotswold Kitchen
- Rick Stein's Australia
- Rick Stein's India
- Rick Stein's Long Weekends
- Rick Stein’s Cornwall
- Rick Stein’s Food Stories
- Sara’s Weeknight Meals
- Shane Delia's Spice Journey
- Simply Ming
- Somewhere South with Chef Vivian Howard
- Steven Raichlen’s Planet Barbecue
- The Cook Up with Adam Liaw
- The Dooky Chase Kitchen: Leah's Legacy
- The Key Ingredient
- The Life of Loi: Mediterranean Secrets

</details>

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
