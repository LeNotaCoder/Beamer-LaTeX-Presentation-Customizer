"""
Chunk summarization using LLM
"""
from typing import List
from models import ChunkSummary
from llm_wrapper import HuggingFaceLLM


class ChunkSummarizer:
    """Generate LLM summaries for each chunk."""
    
    def __init__(self, llm: HuggingFaceLLM):
        self.llm = llm
        self.summaries: List[ChunkSummary] = []
    
    def summarize_chunk(self, chunk: str, chunk_num: int) -> ChunkSummary:
        """Generate summary for a single chunk using LLM."""
        print(f"\n[CHUNK SUMMARIZER] Summarizing chunk {chunk_num}...")
        
        # Truncate if too long (prompt economy)
        chunk_to_summarize = chunk[:4000] if len(chunk) > 4000 else chunk
        
        prompt = f"""
You are transforming the content below into a clean, structured, slide-ready summary.

ENHANCED REQUIREMENTS:
- Write **a clear main title** summarizing the overall idea.
- If multiple themes/topics exist, create **multiple section titles**.
- Under each section title, provide the summary as paragraph.
- Paragraph must be short, precise, and information-dense.
- STRICT: Preserve math fidelity.
  * Do NOT rewrite or simplify equations incorrectly.
  * Keep all math expressions exactly as they appear.
  * Preserve display math (`$$` or \\[ ... \\]) and inline math (`$...$`).
- STRICT: Preserve tables.
  * If a table is present, summarize its key meaning.
  * Do NOT modify table values.
  * Do NOT attempt to regenerate a full table.
- If content includes equations or tables, add a subheading:
  * "### Mathematical Concepts"
  * "### Table Insights"
- Structure the output cleanly so it can be directly converted into Beamer slides.

CONTENT:
{chunk_to_summarize}

OUTPUT FORMAT:
# Main Title

## Section Title 1
- point 1
- point 2
- ...
### Mathematical Concepts (only if applicable)
- exact equation: $$ ... $$
### Table Insights (only if applicable)
- summary of what the table shows

## Section Title 2 (only if needed)
- point 1
- point 2
- ...

Only output the structured summary. No explanations.
"""

        response = self.llm.generate(prompt, max_tokens=400)
        
        summary_text = response.strip() if response else f"Content from chunk {chunk_num} (no LLM response)."
        
        # Extract key points heuristically
        key_points = []
        # Try to find lines that look like bullet points
        for line in summary_text.splitlines():
            l = line.strip(" \t-•*")
            if len(l) > 8 and len(key_points) < 5:
                # Avoid repeating first sentence as a key point
                if l not in key_points:
                    key_points.append(l[:200])
        
        if not key_points:
            # fallback: split summary into chunks
            words = summary_text.split()
            key_points = [" ".join(words[i:i+6]) for i in range(0, min(len(words), 30), 6)]
            key_points = key_points[:5]
        
        chunk_summary = ChunkSummary(
            chunk_num=chunk_num,
            original_length=len(chunk),
            summary=summary_text[:1000],
            key_points=key_points[:5]
        )
        
        self.summaries.append(chunk_summary)
        print(f"  ✓ Summary (truncated): {chunk_summary.summary[:120]}...")
        print(f"  ✓ Key points: {len(chunk_summary.key_points)}")
        
        return chunk_summary
    
    def get_all_summaries(self) -> List[ChunkSummary]:
        """Return all chunk summaries."""
        return self.summaries
