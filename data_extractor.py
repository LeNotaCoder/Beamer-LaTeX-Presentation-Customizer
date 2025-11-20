"""
Data extraction from PDF and TEX files
"""
import fitz
from pathlib import Path
from models import ExtractedData


class DataExtractor:
    """Extract raw data from PDF or TEX files - line by line."""

    @staticmethod
    def from_pdf(filepath: str) -> ExtractedData:
        """Extract text from PDF - line by line using PyMuPDF (fitz)."""
        print("[STEP 1] Extracting data from PDF (line by line)...")
        lines = []
        try:
            doc = fitz.open(filepath)
            for page_num, page in enumerate(doc):
                text = page.get_text("text")
                if not text:
                    text_dict = page.get_text("dict")
                    blocks = text_dict.get("blocks", []) if isinstance(text_dict, dict) else []
                    text_parts = []
                    for block in blocks:
                        if "lines" in block:
                            for line in block["lines"]:
                                for span in line.get("spans", []):
                                    text_parts.append(span.get("text", ""))
                    text = "\n".join(text_parts)

                if not text:
                    # Skip blank pages gracefully
                    continue

                for line in text.splitlines():
                    lines.append({
                        "page": page_num + 1,
                        "content": line,
                        "length": len(line)
                    })
            doc.close()
        except Exception as e:
            raise ValueError(f"Failed to read PDF: {e}")

        reconstructed_text = "\n".join(line["content"] for line in lines)

        print(f"  ✓ Extracted {len(lines)} lines from {len(set(l['page'] for l in lines)) if lines else 0} pages")
        print(f"  ✓ Total characters: {len(reconstructed_text)}")

        return ExtractedData(
            raw_text=reconstructed_text,
            file_type="pdf",
            total_chars=len(reconstructed_text)
        )

    @staticmethod
    def from_tex(filepath: str) -> ExtractedData:
        """Extract text from TEX file - line by line."""
        print("[STEP 1] Extracting data from TEX (line by line)...")
        lines = []
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                for line_num, line in enumerate(f, 1):
                    line_content = line.rstrip("\n\r")
                    lines.append({
                        "line_number": line_num,
                        "content": line_content,
                        "length": len(line_content)
                    })
        except Exception as e:
            raise ValueError(f"Failed to read TEX: {e}")

        reconstructed_text = "\n".join(line["content"] for line in lines)

        print(f"  ✓ Extracted {len(lines)} lines from file")
        print(f"  ✓ Total characters: {len(reconstructed_text)}")
        print(f"  ✓ Non-empty lines: {len([l for l in lines if l['content'].strip()])}")

        return ExtractedData(
            raw_text=reconstructed_text,
            file_type="tex",
            total_chars=len(reconstructed_text)
        )

    @staticmethod
    def load(filepath: str) -> ExtractedData:
        """Auto-detect and load file."""
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        if filepath.suffix.lower() == ".pdf":
            return DataExtractor.from_pdf(str(filepath))
        elif filepath.suffix.lower() == ".tex":
            return DataExtractor.from_tex(str(filepath))
        else:
            raise ValueError(f"Unsupported format: {filepath.suffix}")
