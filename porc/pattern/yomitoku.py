import logging
import time
from pathlib import Path

from porc.pattern.base import BasePattern, Result

logging.getLogger("yomitoku.base").setLevel(logging.ERROR)


class Pattern(BasePattern):
    def __init__(self, device: str = "cuda") -> None:
        self.name: str = f"yomitoku-{device}"
        self.analyzer = None
        self.device = device

    def process(self, target_file: Path) -> Result:
        import cv2
        from yomitoku import DocumentAnalyzer  # type: ignore

        if self.analyzer is None:
            self.analyzer = DocumentAnalyzer(visualize=False, device=self.device)

        img = cv2.imread(str(target_file), cv2.IMREAD_UNCHANGED)
        print(f"  Image size: {img.nbytes / 1024 / 1024} MB")
        print(f"  Image shape: {img.shape}")

        before = time.perf_counter()
        assert self.analyzer is not None
        analyzed, ocr_vis, layout_vis = self.analyzer(img)
        process_time = time.perf_counter() - before

        content_text = []
        for paragraph in analyzed.paragraphs:
            # if paragraph.role is not None:
            #     continue
            content_text.append(paragraph.contents)

        return Result(
            content_text="".join(content_text),
            time=process_time,
        )
