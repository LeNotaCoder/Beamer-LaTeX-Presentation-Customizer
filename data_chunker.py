"""
Data chunking utilities
"""
from typing import List
from models import ExtractedData


class DataChunker:
    """Split extracted data into chunks."""
    
    @staticmethod
    def chunk_data(extracted_data: ExtractedData, num_chunks: int = 5) -> List[str]:
        """Split data into roughly equal chunks by character count."""
        text = extracted_data.raw_text or ""
        if not text:
            return ["" for _ in range(num_chunks)]
        chunk_size = max(1, len(text) // num_chunks)
        
        chunks = []
        for i in range(num_chunks):
            start = i * chunk_size
            end = start + chunk_size if i < num_chunks - 1 else len(text)
            chunks.append(text[start:end])
        
        print(f"\n[DATA CHUNKER] Split data into {num_chunks} chunks:")
        for i, chunk in enumerate(chunks, 1):
            pct = (len(chunk)/len(text)*100) if len(text)>0 else 0
            print(f"  Chunk {i}: {len(chunk)} chars ({pct:.1f}%)")
        
        return chunks
