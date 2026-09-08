from __future__ import annotations
class TesseractOCR:
    def ocr(self, image_bytes: bytes) -> str:
        try:
            import io
            from PIL import Image
            import pytesseract
            return pytesseract.image_to_string(Image.open(io.BytesIO(image_bytes)))
        except Exception as e:
            return f"[OCR unavailable: {e}. Install tesseract + pytesseract for image evidence.]"
