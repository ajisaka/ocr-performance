from pathlib import Path

import click

from porc.imager.postprocess import apply_noise
from porc.imager.text import text_to_image
from porc.imager.xhtml import xhtml_to_image
from porc.pattern.all import all_patterns
from porc.processor import Source, process
from porc.score import score_all
from porc.text import text_all

TypePath = click.types.Path(path_type=Path)


@click.group(context_settings={"show_default": True})
@click.pass_context
def main(ctx: click.Context) -> None:
    # ctx.obj = App()
    pass


@main.command(name="convert")
@click.argument("source", type=TypePath, required=True)
@click.argument("destination", type=TypePath, required=True)
@click.option(
    "--width", type=int, help="Viewport width in pixels for paged screenshots."
)
@click.option(
    "--height", type=int, help="Viewport height in pixels for paged screenshots."
)
@click.option(
    "--font-size",
    type=int,
    help="Base font size in pixels applied to body (e.g. 18).",
)
@click.option(
    "--strip-ruby",
    is_flag=True,
    help="Remove ruby annotations (<rt>, <rp>, <ruby>) before rendering.",
)
@click.option(
    "--remove-selector",
    "remove_selectors",
    multiple=True,
    help="CSS selector(s) to drop before rendering. Can be passed multiple times.",
)
@click.option(
    "--noise",
    type=click.Choice(
        ["gaussian", "salt-pepper", "poisson", "speckle"], case_sensitive=False
    ),
    help="Post-process with a noise type.",
)
@click.option(
    "--page",
    type=int,
    default=1,
    show_default=True,
    help="1-based page index to capture when paging by size.",
)
def command_convert(
    source: Path,
    destination: Path,
    width: int | None,
    height: int | None,
    font_size: int | None,
    strip_ruby: bool,
    remove_selectors: tuple[str, ...],
    noise: str | None,
    page: int,
) -> None:
    if (width is None) != (height is None):
        raise click.UsageError("Provide both --width and --height to page by size.")
    if page < 1:
        raise click.UsageError("--page must be 1 or greater.")
    if width is not None and width <= 0:
        raise click.UsageError("--width must be positive.")
    if height is not None and height <= 0:
        raise click.UsageError("--height must be positive.")
    if page > 1 and width is None:
        raise click.UsageError("--page requires --width and --height.")
    if font_size is not None and font_size <= 0:
        raise click.UsageError("--font-size must be positive.")

    is_html = source.suffix.lower() in {".html", ".htm", ".xhtml", ".xml"}

    destination.parent.mkdir(parents=True, exist_ok=True)

    if is_html:
        xhtml_to_image(
            source,
            destination,
            width=width,
            height=height,
            nth_page=page,
            font_size=font_size,
            strip_ruby=strip_ruby,
            remove_selectors=remove_selectors or None,
        )
    else:
        text_to_image(
            source,
            destination,
            width=width,
            height=height,
            nth_page=page,
            font_size=font_size,
        )

    destination.with_suffix(source.suffix).symlink_to(source.absolute())

    if noise:
        apply_noise(destination, noise=noise)


@main.command(name="score")
@click.argument("result-dir", type=TypePath, required=True)
def command_score(result_dir: Path) -> None:
    for score in score_all(result_dir):
        print(score)


@main.command(name="start")
@click.argument("source", type=TypePath, required=True)
@click.argument("result", type=TypePath, required=True)
def command_start(source: Path, result: Path) -> None:
    _source = Source.from_path(source)
    for pattern in all_patterns:
        processed = process(_source, result, pattern)
        print(f"  Time: {processed.result.time:.2f}s")
        print(f"  Price: ${processed.result.price or 0:.5f}")


@main.command(name="text")
@click.argument("result-dir", type=TypePath, required=True)
@click.argument("text-dir", type=TypePath, required=True)
def command_text(result_dir: Path, text_dir: Path) -> None:
    text_all(result_dir, text_dir)


if __name__ == "__main__":
    main()
