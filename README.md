# Resonance Null Ø

[Visit the engineering site](https://resonance-null.github.io/) · [Українською](https://resonance-null.github.io/uk/)

Home of Resonance Null's public engineering work, research and editions. The site uses static HTML and CSS. GitHub Pages serves the `docs` directory at the root of `resonance-null.github.io`.

Preview the source from the repository root with `python3 -m http.server 8000 --directory docs`.

When editing the homepage, update both `docs/index.html` and `docs/uk/index.html`. Keep their canonical URLs distinct, cross-link the language editions and link work to its public source. The root sitemap also lists the canonical pages of Evidence-gated Workflows.

Run `python3 -B scripts/check_site.py` before publishing. The Pages workflow runs the same check before deployment. The editable share card is in `design/share-card.html` and is rendered at 1200 by 630 pixels.

## Quantum software notes

[Read the series](https://resonance-null.github.io/research/) · [Українською](https://resonance-null.github.io/uk/research/)

Edit both versions in `design/research/` and the shared structure in `scripts/build_research.py`. Run `python3 -B scripts/build_research.py` to refresh the static pages and RSS feeds. The executable examples are in `docs/research/code/`. Keep frozen data links pinned to the audited revision. For covers, preview on port 8000 and run `python3 -B scripts/research_cards.py` with Python Playwright, Chrome and Noto Serif Display installed. Check both editions and the mobile layout before running the site check.
