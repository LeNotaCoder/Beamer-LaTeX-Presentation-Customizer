"""
Data chunking utilities
"""
import re
from typing import List
from models import ExtractedData

class DataChunker:
    """Split extracted data into semantic chunks based on research-paper section boundaries."""

    SECTION_PATTERN = re.compile(
        r'(?m)^('
        r'(?:\d+(?:\.\d+)*)\s*[\.:]|'          # Numbered sections: 1., 2.3., 4.1.2:
        r'(?:[IVXLCDM]+\.)\s*|'                # Roman numerals: I., IV., VIII.
        r'(?:Abstract|Introduction|Method|Methods|Materials|Results|Discussion|Conclusion|References)'
        r')'
    )

    @staticmethod
    def chunk_data(extracted_data: ExtractedData, target_chunk_size: int = 4000) -> List[str]:
        text = extracted_data.raw_text or ""
        if not text:
            return []

        chunks = []
        idx = 0
        N = len(text)

        while idx < N:
            end_idx = min(idx + target_chunk_size, N)

            # Look ahead for next section boundary
            match = DataChunker.SECTION_PATTERN.search(text, pos=end_idx)

            if match:
                split_at = match.start()
            else:
                split_at = end_idx  # fallback to simple split

            # Add cleaned chunk
            chunk = text[idx:split_at].strip()
            if chunk:
                chunks.append(chunk)

            idx = split_at

        # Logging
        print(f"\n[DATA CHUNKER] Created {len(chunks)} semantic chunks:")
        for i, c in enumerate(chunks, 1):
            pct = (len(c) / len(text)) * 100
            print(f"  Chunk {i}: {len(c)} chars ({pct:.1f}%)")

        return chunks


