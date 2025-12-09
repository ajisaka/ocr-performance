import html
import tempfile
from pathlib import Path

from charset_normalizer import from_path

from .xhtml import xhtml_to_image


def text_to_image(
    source: Path,
    destination: Path,
    *,
    width: int | None = None,
    height: int | None = None,
    nth_page: int = 1,
    font_size: int | None = None,
) -> None:
    text = _read_text_with_autofix(source)
    html_doc = _wrap_text_as_html(text)

    with tempfile.NamedTemporaryFile(
        delete=False, suffix=".html", mode="w", encoding="utf-8"
    ) as tmp:
        tmp.write(html_doc)
        tmp_path = Path(tmp.name)

    try:
        xhtml_to_image(
            tmp_path,
            destination,
            width=width,
            height=height,
            nth_page=nth_page,
            font_size=font_size,
        )
    finally:
        tmp_path.unlink(missing_ok=True)


def _wrap_text_as_html(text: str) -> str:
    escaped = html.escape(text.replace("\r\n", "\n"))
    body = escaped.replace("\n", "<br>")
    return (
        "<!doctype html>"
        "<html>"
        '<head><meta charset="utf-8"></head>'
        '<body><div class="text-content">'
        f"{body}"
        "</div></body>"
        "</html>"
    )


def _read_text_with_autofix(path: Path) -> str:
    match = from_path(path).best()
    if match and match.encoding:
        return str(match)
    return path.read_text(encoding="utf-8", errors="replace")
