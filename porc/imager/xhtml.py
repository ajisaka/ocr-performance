import re
from io import BytesIO
from pathlib import Path
from typing import Iterable

from charset_normalizer import from_path
from PIL import Image
from playwright.sync_api import Page, ViewportSize, sync_playwright


def xhtml_to_image(
    source: Path,
    destination: Path,
    width: int | None = None,
    height: int | None = None,
    nth_page: int = 1,
    strip_ruby: bool = False,
    font_size: int | None = None,
    remove_selectors: Iterable[str] | None = None,
) -> None:
    html = _read_text_with_autofix(source)
    if strip_ruby:
        html = _remove_ruby(html)

    with sync_playwright() as p:
        viewport = None
        if width is not None and height is not None:
            viewport = ViewportSize(width=width, height=height)

        browser = p.chromium.launch()
        context = browser.new_context(viewport=viewport)
        page = context.new_page()

        page.set_content(html, wait_until="domcontentloaded")
        style_lines = [
            "body {",
            "    writing-mode: vertical-rl;",
            "    -webkit-writing-mode: vertical-rl;",
            '    font-family: "Noto Serif JP", serif;',
            "    background: white;",
            "    padding: 2em;",
        ]
        if font_size is not None:
            style_lines.append(f"    font-size: {font_size}px;")
        style_lines.append("}")

        page.add_style_tag(content="\n".join(style_lines))
        page.wait_for_load_state("networkidle")

        if remove_selectors:
            _remove_elements(page, remove_selectors)

        if width is not None and height is not None:
            data = page.screenshot(full_page=True)
            _crop_page_image(data, destination, width, height, nth_page)
        else:
            page.screenshot(path=destination, full_page=True)
            data = None
        browser.close()


def _crop_page_image(
    image_bytes: bytes, destination: Path, width: int, height: int, nth_page: int
) -> None:
    with Image.open(BytesIO(image_bytes)) as img:
        # Vertical writing spreads horizontally, so paginate from right to left.
        target_width = min(width, img.width)
        target_height = min(height, img.height)

        left = max(img.width - (nth_page * target_width), 0)
        box = (
            left,
            0,
            min(left + target_width, img.width),
            target_height,
        )
        cropped = img.crop(box)
        cropped.save(destination)


def _read_text_with_autofix(path: Path) -> str:
    match = from_path(path).best()
    if match and match.encoding:
        return str(match)
    return path.read_text(encoding="utf-8", errors="replace")


def _remove_ruby(html: str) -> str:
    # Drop ruby annotations while keeping base text.
    html = re.sub(r"<rt[^>]*>.*?</rt>", "", html, flags=re.IGNORECASE | re.DOTALL)
    html = re.sub(r"<rp[^>]*>.*?</rp>", "", html, flags=re.IGNORECASE | re.DOTALL)
    html = re.sub(r"</?ruby[^>]*>", "", html, flags=re.IGNORECASE)
    return html


def _remove_elements(page: Page, selectors: Iterable[str]) -> None:
    for selector in selectors:
        page.evaluate(
            "s => { document.querySelectorAll(s).forEach(el => el.remove()); }",
            selector,
        )
