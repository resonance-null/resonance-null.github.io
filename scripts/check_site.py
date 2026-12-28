"""Check static discovery metadata before deploying the Pages site."""

import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[1] / "docs"
ORIGIN = "https://resonance-null.github.io"
EDITIONS = {"en": "/", "uk": "/uk/"}
AUDIT_CASES = {"en": "/audits/curiousbenchmarks/", "uk": "/uk/audits/curiousbenchmarks/"}
ALTERNATES = {**{lang: ORIGIN + route for lang, route in EDITIONS.items()},
              "x-default": ORIGIN + "/"}
SHARE_IMAGE = ORIGIN + "/assets/share.jpg"
CONTACT_SOURCE_SCRIPT = "/assets/contact-source.js"
X_HANDLE = "@Resonance_Null"
AUDITS = "https://github.com/resonance-null-backend/audits"
CONTRIBUTIONS = "https://github.com/resonance-null-backend/open-source-contributions"
LEZO_CHRONOLOGY = CONTRIBUTIONS + "/blob/main/benchmark-lezo/CHRONOLOGY.md"
OFFICIAL_PROFILES = {
    "https://github.com/resonance-null",
    "https://x.com/Resonance_Null",
    "https://www.instagram.com/resonance.null/",
    "https://www.threads.com/@resonance.null",
}


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = {}
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.setdefault(tag, []).append(dict(attrs))


def require(condition, why):
    if not condition:
        raise SystemExit(why)


def check_research(urls):
    for lang, root in EDITIONS.items():
        here = root + "research/"
        home = Document(SITE / root.strip("/") / "index.html").tags
        require(any(tag["href"] == here for tag in home["a"]), f"{root}: missing research link")
        feed = ElementTree.parse(SITE / here.strip("/") / "feed.xml")
        articles = [item.findtext("link") for item in feed.findall("./channel/item")]
        expected = [ORIGIN + here + key + "/" for key in ("swap", "norm", "phase", "audit")]
        require(articles == expected, f"{here}: research feed mismatch")
        for url in [ORIGIN + here, *articles]:
            route = urlsplit(url).path
            path = SITE / route.strip("/") / "index.html"
            page = Document(path).tags
            require(url in urls and len(page["h1"]) == 1 and page["html"] == [{"lang": lang}],
                    f"{route}: sitemap, heading or language")
            require([tag["href"] for tag in page["link"] if tag["rel"] == "canonical"] == [url],
                    f"{route}: verify canonical URL")
            en = ORIGIN + route.removeprefix("/uk") if lang == "uk" else url
            alternates = {tag["hreflang"]: tag["href"] for tag in page["link"] if "hreflang" in tag}
            require(alternates == {"en": en, "uk": en.replace(ORIGIN, ORIGIN + "/uk"), "x-default": en},
                    f"{route}: language pairing")
            meta = {tag.get("property", tag.get("name")): tag.get("content") for tag in page["meta"]}
            card = meta["og:image"]
            require(meta["og:url"] == url and meta["twitter:image"] == card
                    and card.startswith(ORIGIN + "/research/cards/")
                    and (SITE / urlsplit(card).path.lstrip("/")).is_file(), f"{route}: preview")
            kit = "https://github.com/resonance-null-backend/quantum-audit/releases/"
            release = kit + "tag/v1.0.0"
            pdf = kit + "download/v1.0.0/Quantum-software-notes-" + lang.upper() + ".pdf"
            require({release, pdf} <= {a["href"] for a in page["a"]}, f"{route}: report links")
            for tag in page["a"]:
                link = urlsplit(tag["href"])
                if link.netloc or not link.path:
                    continue
                target = SITE / link.path.lstrip("/")
                if link.path.endswith("/"):
                    target /= "index.html"
                require(target.is_file(), f"{route}: missing {link.path}")


def main():
    require((SITE / CONTACT_SOURCE_SCRIPT.lstrip("/")).is_file(), "Missing contact source script")
    titles = set()
    for lang, route in EDITIONS.items():
        path = SITE / route.lstrip("/") / "index.html"
        source = path.read_text(encoding="utf-8")
        page = Document(path).tags
        links = page["link"]
        meta = {tag.get("property", tag.get("name")): tag.get("content")
                for tag in page["meta"]}
        canonical = ORIGIN + route
        require(page["html"] == [{"lang": lang}], f"{path}: wrong document language")
        require(len(page.get("h1", [])) == 1, f"{path}: expected one primary heading")
        require([link["href"] for link in links if link["rel"] == "canonical"] == [canonical],
                f"{path}: wrong canonical URL")
        alternates = [link for link in links if link["rel"] == "alternate"]
        require(len(alternates) == len(ALTERNATES)
                and {link["hreflang"]: link["href"] for link in alternates} == ALTERNATES,
                f"{path}: language alternatives must be reciprocal")
        require(meta.get("og:url") == canonical and meta.get("og:image") == SHARE_IMAGE,
                f"{path}: share card URL does not match the page")
        require(meta.get("description") and meta.get("og:title")
                and "noindex" not in (meta.get("robots") or "").lower(),
                f"{path}: missing public search metadata")
        titles.add(meta["og:title"])
        require(meta.get("twitter:site") == X_HANDLE, f"{path}: wrong X account on share card")
        profile_links = [link["href"] for link in page["a"] if link.get("rel") == "me"]
        require(len(profile_links) == len(OFFICIAL_PROFILES) and set(profile_links) == OFFICIAL_PROFILES,
                f"{path}: official profile links differ")

        other_lang = "uk" if lang == "en" else "en"
        require(any(link.get("href") == EDITIONS[other_lang] and link.get("lang") == other_lang
                    for link in page["a"]), f"{path}: missing visible language switch")
        audit_edition = "README.md" if lang == "en" else "README.uk.md"
        audit_catalog = AUDITS if lang == "en" else AUDITS + "/blob/main/" + audit_edition
        audit_report = AUDITS + "/blob/main/curiousbenchmarks/2026-12-03/" + audit_edition
        require({audit_catalog, audit_report} <= {link.get("href") for link in page["a"]},
                f"{path}: missing the audit catalog or report in {lang}")
        require(AUDIT_CASES[lang] in {link.get("href") for link in page["a"]},
                f"{path}: missing the localized CuriousBenchmarks case")
        require(any(link.get("href") == AUDIT_CASES[lang] and "data-carry-contact-source" in link
                    for link in page["a"]), f"{path}: the case link must carry the channel when known")

        contributions_edition = CONTRIBUTIONS if lang == "en" else CONTRIBUTIONS + "/blob/main/README.uk.md"
        require({contributions_edition, LEZO_CHRONOLOGY} <= {link.get("href") for link in page["a"]},
                f"{path}: missing contribution record or chronology link")

        require(any(section.get("id") == "contact" and section.get("aria-labelledby") == "contact-title"
                    for section in page["section"])
                and any(link.get("href") == "#contact" for link in page["a"]),
                f"{path}: missing contact navigation or destination")
        contact_links = [urlsplit(link["href"]) for link in page["a"]
                         if link["href"].startswith("mailto:")]
        expected_subject = "Repository review" if lang == "en" else "Перевірка репозиторію"
        require(any(tag.get("src") == CONTACT_SOURCE_SCRIPT and "defer" in tag for tag in page["script"])
                and len([link for link in page["a"] if "data-contact-source" in link]) == 1,
                f"{path}: missing the optional source on the repository review email")
        for subject in (expected_subject, "Reuse permission"):
            require(any(link.path == "resonancenull@proton.me"
                        and parse_qs(link.query) == {"subject": [subject]}
                        for link in contact_links), f"{path}: missing email link for {subject!r}")

        for tag, attribute in (("img", "src"), ("link", "href")):
            for element in page.get(tag, []):
                ref = element[attribute]
                if ref.startswith("/") and not ref.endswith("/"):
                    require((SITE / ref.lstrip("/")).is_file(), f"{path}: missing asset {ref}")
        if lang == "en":
            schema = json.loads(source.split('<script type="application/ld+json">', 1)[1]
                                .split("</script>", 1)[0])
            require(any(item["@type"] == "WebSite" and item["url"] == ORIGIN + "/"
                        and item["name"] == "Resonance Null" for item in schema["@graph"]),
                    f"{path}: missing site identity")
            require(any(item["@type"] == "Organization"
                        and set(item.get("sameAs", [])) == set(profile_links)
                        for item in schema["@graph"]), f"{path}: organization links differ from visible profiles")

    require(len(titles) == len(EDITIONS), "The two editions need distinct share titles")
    require((SITE / "assets/share.jpg").is_file(), "Missing share card")
    for lang, route in AUDIT_CASES.items():
        path = SITE / route.lstrip("/") / "index.html"
        case = Document(path).tags
        meta = {tag.get("property", tag.get("name")): tag.get("content") for tag in case["meta"]}
        image = f"/assets/share-curiousbenchmarks-{lang}.jpg"
        require(case["html"] == [{"lang": lang}] and len(case["h1"]) == 1,
                f"{path}: missing language or primary heading")
        require(meta.get("og:url") == ORIGIN + route and meta.get("og:image") == ORIGIN + image
                and meta.get("twitter:image") == ORIGIN + image,
                f"{path}: mismatched share metadata")
        require({link["hreflang"]: link["href"] for link in case["link"] if link["rel"] == "alternate"}
                == {"en": ORIGIN + AUDIT_CASES["en"], "uk": ORIGIN + AUDIT_CASES["uk"],
                    "x-default": ORIGIN + AUDIT_CASES["en"]}, f"{path}: invalid language alternates")
        require(any(link["href"].endswith(f"/curiousbenchmarks-merged-{lang}.pdf") for link in case["a"]),
                f"{path}: missing the updated language PDF")
        require(any(link["href"] == EDITIONS[lang] + "#contact" and "data-carry-contact-source" in link
                    for link in case["a"])
                and any(tag.get("src") == CONTACT_SOURCE_SCRIPT and "defer" in tag for tag in case["script"]),
                f"{path}: missing the direct localized contact route")
        for card in ("workflows", "ontology", "curiousbenchmarks"):
            require((SITE / f"assets/share-{card}-{lang}.jpg").is_file(),
                    f"Missing {card} social card for {lang}")
    missing = Document(SITE / "404.html").tags
    require(len(missing.get("h1", [])) == 1
            and {"name": "robots", "content": "noindex"} in missing["meta"],
            "The 404 page needs a main heading and noindex")
    require({"/", "/uk/", "/#work", "/#contact"} <= {link["href"] for link in missing["a"]},
            "The 404 page needs working routes back to both editions, work and contact")
    require(all((SITE / image["src"].lstrip("/")).is_file() for image in missing["img"]),
            "The 404 page uses a missing image")
    sitemap = ElementTree.parse(SITE / "sitemap.xml")
    urls = [node.text for node in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    require(len(urls) == len(set(urls)) and all(url and url.startswith(ORIGIN + "/") for url in urls),
            "The sitemap must contain unique HTTPS URLs on this host")
    require(set(ALTERNATES.values()) <= set(urls), "The sitemap must contain both homepage URLs")
    require({ORIGIN + route for route in AUDIT_CASES.values()} <= set(urls),
            "The sitemap must contain both audit case URLs")
    text_urls = (SITE / "sitemap.txt").read_text(encoding="utf-8").splitlines()
    require(len(text_urls) == len(set(text_urls))
            and all(url.startswith(ORIGIN + "/") and not any(ch.isspace() for ch in url) for url in text_urls),
            "The text sitemap must contain unique HTTPS URLs on this host, one per line")
    require(set(urls) <= set(text_urls), "The text sitemap must include the root XML sitemap URLs")
    require(ORIGIN + "/404.html" not in text_urls, "The 404 page must stay out of the sitemaps")
    robots = set((SITE / "robots.txt").read_text(encoding="utf-8").splitlines())
    require({f"Sitemap: {ORIGIN}/sitemap.xml", f"Sitemap: {ORIGIN}/sitemap.txt"} <= robots,
            "The host robots.txt must advertise both root sitemap formats")
    check_research(urls)
    print(f"Verified both homepages, the 404 page, share card, {len(urls)} XML and {len(text_urls)} text sitemap URLs")


if __name__ == "__main__":
    main()
