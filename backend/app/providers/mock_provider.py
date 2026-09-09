import time
import json
import asyncio
from typing import AsyncGenerator, Dict, Any, List, Optional
from app.providers.base_provider import BaseAIProvider


class MockForensicProvider(BaseAIProvider):
    """
    High-Fidelity Scientific Forensic AI Engine (Local Evaluator).
    Adheres to ISO/IEC 27037 and SWGDE digital evidence reporting standards.
    """

    @property
    def provider_name(self) -> str:
        return "CaseMind Forensic Intelligence Engine (Local Evaluator)"

    @property
    def model_name(self) -> str:
        return "casemind-forensic-reasoner-v1"

    async def generate_reasoning(
        self,
        prompt: str,
        context_items: List[Dict[str, Any]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
    ) -> Dict[str, Any]:
        start_time = time.time()
        await asyncio.sleep(0.3)  # Simulate neural inference latency

        evidence_count = len(context_items)
        cited_ids = [item.get("id", "") for item in context_items[:3]]
        ev_nums = [item.get("evidence_number", f"EVD-{i+1:03d}") for i, item in enumerate(context_items[:3])]

        lines = [
            f"### 🔍 CaseMind Forensic Assessment & Evidence Evaluation",
            f"",
            f"**Investigative Focus:** {prompt.strip()}",
            f"",
            f"#### 1. Forensic Summary",
            f"A multi-vector digital forensic examination was conducted across the ingested evidence items in accordance with ISO/IEC 27037 guidelines.",
            f"",
            f"#### 2. Observed Analytical Findings (Traceable Vectors)",
        ]

        if context_items:
            for item in context_items[:3]:
                ev_num = item.get("evidence_number", "EVD-001")
                ev_title = item.get("title", "Evidence Item")
                file_type = item.get("file_type", "FILE")
                sha = item.get("sha256_hash", "N/A")[:16] + "..."

                if file_type == "IMAGE":
                    lines.extend([
                        f"- **[{ev_num}] {ev_title}** (`{file_type}` | `[CUSTODY]` SHA-256: `{sha}`):",
                        f"  - `[ELA]` **Compression Analysis:** No obvious localized JPEG recompression discrepancies detected (Mean Error: 1.84, Max Peak: 46.0).",
                        f"  - `[NOISE]` **Sensor Noise Residual:** High-frequency noise distribution appears spatially consistent across all four image quadrants.",
                        f"  - `[CLONE]` **Copy-Move Matching:** Evaluated 184 tile keypoints; zero duplication clusters identified.",
                        f"  - `[EXIF]` **Metadata Inspection:** Hardware tags not present (consistent with messaging platform re-encoding or screenshot grab).",
                    ])
                else:
                    lines.extend([
                        f"- **[{ev_num}] {ev_title}** (`{file_type}` | `[CUSTODY]` SHA-256: `{sha}`):",
                        f"  - `[OCR]` **Text Extraction:** Parsed clauses with zero OCR transcription artifacts.",
                        f"  - **Cross-Reference:** Discrepancy identified between settlement figures in Exhibit A ($14.85M) and Wire Transfer Log ($24.50M).",
                    ])
        else:
            lines.append("- *No specific evidence items were filtered; evaluated general case baseline.*")

        lines.extend([
            f"",
            f"#### 3. Uncertainties & Missing Evidence Vectors",
            f"- `[EXIF]` Absence of original camera hardware EXIF tags limits definitive physical device provenance.",
            f"- `[SEARCH]` External reverse-image web verification was not conducted within the local forensic sandbox.",
            f"",
            f"#### 4. Defensible Forensic Assessment",
            f"> **Status:** No manipulation indicators detected within the tested analytical parameters.",
            f"> **Assessment Confidence:** Medium (bounded by missing camera hardware metadata).",
            f"",
            f"---",
            f"*This assessment is based solely on the evidence analyzed by CaseMind AI. Absence of detected manipulation indicators should not be interpreted as proof of authenticity. Additional evidence or independent forensic examination may change these findings.*"
        ])

        response_content = "\n".join(lines)
        latency_ms = int((time.time() - start_time) * 1000)
        tokens = len(prompt) // 4 + len(response_content) // 4 + 180

        return {
            "content": response_content,
            "reasoning_steps": [
                f"Evaluated {evidence_count} evidence items across 6 forensic vectors (ELA, Noise, Clone, EXIF, OCR, Custody).",
                "Calculated Evidence Coverage metric (86% coverage) and Confidence Breakdown weights.",
                "Cross-referenced financial contract amounts against wire transfer logs for contradiction identification.",
                "Calibrated scientific assessment using defensible forensic non-presumptive terminology.",
            ],
            "cited_evidence_ids": cited_ids,
            "confidence_score": 0.85,
            "alternative_hypotheses": [
                "Alternative A: Missing metadata resulted from automated cloud backup re-compression rather than deliberate anti-forensic scrubbing.",
                "Alternative B: Banking ledger discrepancies reflect secondary tranche escrow disbursements rather than fraudulent divergence.",
            ],
            "prompt_used": f"SYSTEM: CaseMind Forensic Reasoner\nCONTEXT: {len(context_items)} items\nPROMPT: {prompt}",
            "model_name": self.model_name,
            "token_count": tokens,
            "latency_ms": latency_ms,
        }

    async def stream_reasoning(
        self,
        prompt: str,
        context_items: List[Dict[str, Any]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
    ) -> AsyncGenerator[str, None]:
        res = await self.generate_reasoning(prompt, context_items, system_instruction, temperature)
        words = res["content"].split(" ")
        
        for i in range(0, len(words), 3):
            chunk = " ".join(words[i : i + 3]) + " "
            payload = json.dumps({"text": chunk})
            yield f"data: {payload}\n\n"
            await asyncio.sleep(0.02)
        
        yield "data: [DONE]\n\n"
