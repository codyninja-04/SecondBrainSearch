import re


class MarkdownParser:
    def parse(self, file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                return self._strip(f.read())
        except Exception as e:
            print(f"[ERROR] Markdown parse failed {file_path}: {e}")
            return ""

    def _strip(self, text: str) -> str:
        text = re.sub(r"^---[\s\S]*?---\n", "", text, flags=re.MULTILINE)
        text = re.sub(r"```[\w]*\n([\s\S]*?)```", r"\1", text)
        text = re.sub(r"`([^`]+)`", r"\1", text)
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
        text = re.sub(r"\*{1,3}([^\*]+)\*{1,3}", r"\1", text)
        text = re.sub(r"_{1,3}([^_]+)_{1,3}", r"\1", text)
        text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
        text = re.sub(r"!\[[^\]]*\]\([^\)]+\)", "", text)
        text = re.sub(r"^[-*_]{3,}$", "", text, flags=re.MULTILINE)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()
