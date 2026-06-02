import chardet


class TextParser:
    def parse(self, file_path: str) -> str:
        try:
            with open(file_path, "rb") as f:
                raw = f.read()
            detected = chardet.detect(raw)
            encoding = detected.get("encoding") or "utf-8"
            return raw.decode(encoding, errors="replace").strip()
        except Exception as e:
            print(f"[ERROR] Text parse failed {file_path}: {e}")
            return ""
