import time
from os import environ
from pathlib import Path

from google.api_core.client_options import ClientOptions
from google.cloud import documentai_v1 as documentai

from porc.pattern.base import BasePattern, Result

project_id: str = environ["GOOGLE_PROJECT_ID"]
processor_id: str = environ["GOOGLE_PROCESSOR_ID"]


class Pattern(BasePattern):
    name: str = "google"

    def __init__(
        self,
        location: str = "us",
    ) -> None:
        self.location: str = location

        opts = ClientOptions(api_endpoint=f"{location}-documentai.googleapis.com")
        self.client = documentai.DocumentProcessorServiceClient(client_options=opts)
        self.processor_name = self.client.processor_path(
            project_id, location, processor_id
        )

    def process(self, target_file: Path) -> Result:
        mime_type = "image/jpeg"

        content = target_file.read_bytes()

        before = time.perf_counter()

        raw_document = documentai.RawDocument(content=content, mime_type=mime_type)

        request = documentai.ProcessRequest(
            name=self.processor_name, raw_document=raw_document
        )

        result = self.client.process_document(request=request)
        process_time = time.perf_counter() - before

        content_text = result.document.text

        # https://cloud.google.com/document-ai/pricing
        return Result(
            content_text=content_text.strip(),
            time=process_time,
            price=1.50 / 1000.0,
        )
