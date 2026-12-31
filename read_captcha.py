#!/usr/bin/env python3
"""Read a CAPTCHA image from a URL for testing your own website."""

import argparse
import shutil
import subprocess
import sys
import tempfile
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


MAX_IMAGE_BYTES = 5 * 1024 * 1024


def main():
    parser = argparse.ArgumentParser(
        description="Download a CAPTCHA image and print its OCR result."
    )
    parser.add_argument("url", help="URL of the CAPTCHA image")
    parser.add_argument("--lang", default="eng", help="Tesseract language (default: eng)")
    args = parser.parse_args()

    if urlsplit(args.url).scheme not in {"http", "https"}:
        parser.error("The image URL must use HTTP or HTTPS.")
    if not shutil.which("tesseract"):
        parser.error("Tesseract OCR is required; install it and ensure it is on PATH.")

    request = Request(args.url, headers={"User-Agent": "captcha-test-reader/1.0"})
    try:
        with urlopen(request, timeout=15) as response:
            image = response.read(MAX_IMAGE_BYTES + 1)
        if len(image) > MAX_IMAGE_BYTES:
            raise ValueError("Image exceeds the 5 MiB size limit.")
        if not image:
            raise ValueError("The URL returned an empty response.")

        with tempfile.NamedTemporaryFile(suffix=".img") as image_file:
            image_file.write(image)
            image_file.flush()
            result = subprocess.run(
                [
                    "tesseract",
                    image_file.name,
                    "stdout",
                    "-l",
                    args.lang,
                    "--psm",
                    "7",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        print(result.stdout.strip())
    except (URLError, OSError, ValueError, subprocess.CalledProcessError) as error:
        detail = error.stderr.strip() if isinstance(error, subprocess.CalledProcessError) else str(error)
        print(f"Could not read CAPTCHA image: {detail}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
