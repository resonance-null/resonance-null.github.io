"""Check static discovery metadata before deploying the Pages site."""

import json
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[1] / "docs"
ORIGIN = "https://resonance-null.github.io"
EDITIONS = {"en": "/", "uk": "/uk/"}
ALTERNATES = {**{lang: ORIGIN + route for lang, route in EDITIONS.items()},
              "x-default": ORIGIN + "/"}
SHARE_IMAGE = ORIGIN + "/assets/share.jpg"
X_HANDLE = "@Resonance_Null"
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


def main():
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
    sitemap = ElementTree.parse(SITE / "sitemap.xml")
    urls = [node.text for node in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    require(len(urls) == len(set(urls)) and all(url and url.startswith(ORIGIN + "/") for url in urls),
            "The sitemap must contain unique HTTPS URLs on this host")
    require(set(ALTERNATES.values()) <= set(urls), "The sitemap must contain both homepage URLs")
    require(f"Sitemap: {ORIGIN}/sitemap.xml" in (SITE / "robots.txt").read_text().splitlines(),
            "The host robots.txt must advertise the sitemap")
    print(f"Verified both homepages, the share card and {len(urls)} sitemap URLs")


if __name__ == "__main__":
    main()
