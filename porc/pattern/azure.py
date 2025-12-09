import time
from os import environ
from pathlib import Path

from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from azure.cognitiveservices.vision.computervision.models import OperationStatusCodes
from msrest.authentication import CognitiveServicesCredentials

from porc.pattern.base import BasePattern, Result

endpoint = environ["AZURE_ENDPOINT"]
key = environ["AZURE_KEY"]


class Pattern(BasePattern):
    name: str = "azure"

    def __init__(self) -> None:
        self.client = ComputerVisionClient(endpoint, CognitiveServicesCredentials(key))

    def process(self, target_file: Path) -> Result:
        with open(target_file, "rb") as image_stream:
            read_response = self.client.read_in_stream(image_stream, raw=True)

        before = time.perf_counter()

        read_operation_location = read_response.headers["Operation-Location"]
        operation_id = read_operation_location.split("/")[-1]

        while True:
            read_result = self.client.get_read_result(operation_id)
            if read_result.status not in ["notStarted", "running"]:
                break
            time.sleep(1)

        content_text = []

        if read_result.status == OperationStatusCodes.succeeded:
            for text_result in read_result.analyze_result.read_results:
                lines = sorted(text_result.lines, key=lambda it: -it.bounding_box[0])
                for line in lines:
                    content_text.append(line.text + "\n")

        process_time = time.perf_counter() - before

        # https://azure.microsoft.com/en-us/pricing/details/cognitive-services/computer-vision/
        return Result(
            content_text="".join(content_text),
            time=process_time,
            price=1.0 / 1000.0,
        )
