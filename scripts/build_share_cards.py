"""Export the website's bilingual Open Graph cards using the existing mark."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "docs" / "assets"
FONTS = Path("/usr/share/fonts/truetype/noto")
SIZE = (1200, 630)

CARDS = {
    "workflows": (
        "#172831", "#faf4ea", "#a9c5bb",
        ("INTERACTIVE DEMO", ("Evidence-gated", "Workflows"), "See where a draft stops."),
        ("ІНТЕРАКТИВНЕ ДЕМО", ("Робочі процеси", "з перевіркою доказів"), "Побачте, де зупиняється чернетка."),
    ),
    "ontology": (
        "#faf4ea", "#171b2a", "#914934",
        ("BOOK ONE", ("AI Ontology", "The Organization of Self"), "Research on agent memory and revision."),
        ("КНИГА ПЕРША", ("Онтологія AI", "Організація себе"), "Дослідження пам’яті й перегляду рішень."),
    ),
    "curiousbenchmarks": (
        "#2e1f24", "#faf4ea", "#e7aa94",
        ("ENGINEERING AUDIT", ("CuriousBenchmarks",), "11 of 11 pull requests merged"),
        ("ІНЖЕНЕРНИЙ АУДИТ", ("CuriousBenchmarks",), "Злито 11 із 11 PR"),
    ),
}


def font(family, size):
    return ImageFont.truetype(str(FONTS / f"Noto{family}-Regular.ttf"), size)


def draw_card(mark, palette, copy):
    background, ink, accent = palette
    category, title, caption = copy
    image = Image.new("RGB", SIZE, background)
    draw = ImageDraw.Draw(image)
    draw.text((64, 62), "RESONANCE NULL Ø", font=font("Sans", 25), fill=ink)
    draw.line((64, 113, 1136, 113), fill=accent, width=2)
    draw.text((64, 168), category, font=font("Sans", 24), fill=accent)
    for size in (67, 63, 58, 54, 50):
        headline_font = font("Serif", size)
        if max(draw.textlength(line, font=headline_font) for line in title) <= 740:
            break
    else:
        raise ValueError(f"Card headline does not fit: {title}")
    for index, line in enumerate(title):
        draw.text((64, 236 + index * 83), line, font=headline_font, fill=ink)
    assert draw.textlength(caption, font=font("Sans", 29)) <= 740
    draw.text((64, 476), caption, font=font("Sans", 29), fill=ink)
    draw.rectangle((839, 168, 1136, 466), outline=accent, width=2)
    image.paste(mark, (849, 178))
    return image


def main():
    with Image.open(ASSETS / "imprint-small.webp") as source:
        mark = source.convert("RGB").resize((278, 278), Image.Resampling.LANCZOS)
    for name, card in CARDS.items():
        background, ink, accent, english, ukrainian = card
        for language, copy in (("en", english), ("uk", ukrainian)):
            image = draw_card(mark, (background, ink, accent), copy)
            image.save(ASSETS / f"share-{name}-{language}.jpg", quality=91, optimize=True)


if __name__ == "__main__":
    main()
