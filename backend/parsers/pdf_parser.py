import fitz


class PDFParser:
    def parse(self, file_path: str) -> str:
        try:
            doc = fitz.open(file_path)
            parts = [page.get_text() for page in doc if page.get_text().strip()]
            doc.close()
            if not parts:
                print(f"[WARN] No extractable text in PDF: {file_path}")
                return ""
            return "\n".join(parts)
        except Exception as e:
            print(f"[ERROR] PDF parse failed {file_path}: {e}")
            return ""
