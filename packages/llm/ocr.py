from __future__ import annotations


class TesseractOCR:
    def ocr(self, image_bytes: bytes) -> str:
        try:
            import io

            import pytesseract
            from PIL import Image
            return pytesseract.image_to_string(Image.open(io.BytesIO(image_bytes)))
        except Exception as e:
            return f"[OCR unavailable: {e}. Install tesseract + pytesseract for image evidence.]"
