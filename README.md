# Lupin III Encyclopedia Web Site

This is the source code for the [Lupin III Encyclopedia](https://www.lupinencyclopedia.com/). You can fork it, build it
with [Hugo](https://gohugo.io/), and host a complete reproduction of the site (no paid themes, jQuery plugins, or PHP
server required). If you do host your own version, please acknowledge this repository as the original source.

> **Note:** The `/avrc/` directory on `lupinencyclopedia.com` hosts a separate site
> ([Anime Video Game Resource Center](https://github.com/sprak3000/AnimeVideoGameResourceCenter)) and is not managed by
> this repository.

## Getting Started

### Prerequisites

Install [Hugo](https://gohugo.io/installation/) (v0.158.0+ recommended; built and verified with v0.172.4). For example, on
macOS with Homebrew:

```bash
brew install hugo
```

Python 3 is only needed if you want to refresh the static Anime News Network (ANN) cast/staff snapshots via
`scripts/fetch-ann.py`.

### Clone and Preview Locally

```bash
git clone https://github.com/sprak3000/LupinIIIEncyclopedia.git
cd LupinIIIEncyclopedia
hugo server
```

Open `http://localhost:1313/` in your browser. Hugo automatically reloads the page whenever you edit content, data files,
templates, or CSS.

### Build and Deploy

```bash
hugo --gc --minify
```

Hugo writes the complete static site into `public/`. Upload the contents of `public/` to the web root of
`www.lupinencyclopedia.com`, leaving the separate `/avrc/` directory untouched. Legacy URLs are preserved via 301
redirects in `static/.htaccess` (copied to `public/.htaccess` automatically during the build).

## Repository Layout

- `hugo.toml` — Site configuration (`baseURL`, JSON search output, Markdown + HTML content allowlist).
- `content/anime/` — Anime entries (`pilot-film.html`, `tv-series/`, `theatrical-films/`, `tv-specials/`,
  `original-video-animation/`, `non-lupin/`).
- `content/live-action/` — Live-action films and TV series.
- `content/manga/` — Manga series pages (`manga-view.html` sidebar layout).
- `content/games/` — Video game entries organized by brand/platform.
- `content/music/` — Soundtracks, singles, and albums (including anime OSTs cross-linked from anime infoboxes).
- `content/profile/` — Creator and character profiles (Monkey Punch, Maurice Leblanc, Lupin gang).
- `content/random-loot/` — Newsletters, Kent State Mailing List archive, and miscellaneous features.
- `data/ann/` — Static JSON snapshots of Anime News Network cast/staff credits.
- `data/episodes/` — Structured JSON episode guides rendered by `{{< episode-list >}}`.
- `static/dist/asset/` — Covers, screenshots, galleries, audio, and mailing-list JSON files.
- `static/.htaccess` — Apache 301 redirects from legacy routes.
- `assets/css/lupin.css` — Site stylesheet (inlined & minified by Hugo's asset pipeline).
- `layouts/` — Custom Hugo templates, partials, shortcodes (`episode-list`, `media-gallery`, `ann-credits`), and
  `index.json` (backing the topbar live search).
- `scripts/fetch-ann.py` — Fetches/refreshes static ANN cast & staff JSON snapshots in `data/ann/`.

## Adding and Updating Content

### Add or Update an Anime / Live-Action Entry

1. Place artwork in `static/dist/asset/img/`.
2. Create or edit an `.html` (or `.md`) file under `content/anime/<group>/<slug>.html` or `content/live-action/<slug>.html`:

```yaml
---
title: "Lupin the Third: Example Caper"
url: "/anime/theatrical-films/example-caper/"
anime_group: "theatrical-films"
category_label: "Theatrical Film"
jacket: "green"              # optional: green, red, pink, blue
year: "1979"
image: "/dist/asset/img/anime/film/example.jpg"
weight: 1979
soundtracks:                 # optional: renders Soundtrack pill(s) in the right-hand infobox
  - title: "Example OST"
    url: "/music/example-ost/"
infobox:
  poster: "/dist/asset/img/anime/film/example.jpg"
  rows:
    - label: "Release Date"
      value: "1979 Dec 15"
    - label: "Runtime"
      value: "100 min"
---
```

Use the built-in shortcodes inside tab panes where needed:

- **Image gallery with lightbox**: `{{< media-gallery >}}` (with gallery items or image paths).
- **Episode guide accordion**: `{{< episode-list "first" >}}` (reads `data/episodes/first.json`).
- **ANN cast/staff credits**: `{{< ann-credits "127" >}}` (reads `data/ann/127.json`).

### Update an Episode Guide

Edit the corresponding JSON file in `data/episodes/<series>.json` (each episode supports `num`, `title`, `jp_title`,
`air_date`, `image`, `paragraphs`, `release_dates`, `staff`, and `links` for Watch Now / Review pills). Series with more
than 30 episodes automatically get 25-episode range buttons.

### Add a Game

Create `content/games/<brand>/<system>/<slug>.html` with `brand`, `system`, `year`, `image`, `weight`, and `infobox:`
front matter. Platform notes shown at the top of filtered `/games/` views live in `content/games/_index.md` under
`system_notes:`.

### Add a Music Album or Soundtrack

Create `content/music/<slug>.md` with `title`, `year`, `image`, `infobox:` rows, `tracks:`, and an optional
`anime_link:` (`title` + `url`) to cross-link back to its anime page.

### Refresh ANN Cast & Staff Snapshots

```bash
python3 scripts/fetch-ann.py
```

This updates the static JSON files under `data/ann/` so production builds never depend on live external API requests.

### Update Homepage YouTube Playlists

Edit the `$playlists` slice in `layouts/index.html`.

## Documentation & Contributing

All additional documentation can be found in the [doc](https://github.com/sprak3000/LupinIIIEncyclopedia/tree/master/doc)
folder.

- [Getting Started](https://github.com/sprak3000/LupinIIIEncyclopedia/blob/master/doc/CONTRIBUTING.md)
- [Bug Reports](https://github.com/sprak3000/LupinIIIEncyclopedia/blob/master/doc/CONTRIBUTING.md#bug-reports)
- [Feature Requests](https://github.com/sprak3000/LupinIIIEncyclopedia/blob/master/doc/CONTRIBUTING.md#feature-requests)
- [Pull Requests](https://github.com/sprak3000/LupinIIIEncyclopedia/blob/master/doc/CONTRIBUTING.md#pull-requests)
