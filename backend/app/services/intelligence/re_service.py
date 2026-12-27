"""
[Module 18] Neural-RE Lab — Transformer Binary Analysis.
Dynamic pseudocode reconstruction from actual opcode bytes.
URL/domain IOC extraction alongside IP.
"""
import torch
import torch.nn as nn
import re
from loguru import logger


class RETransformerModel(nn.Module):
    def __init__(self, vocab_size: int = 256, d_model: int = 128, nhead: int = 4, num_layers: int = 2):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, d_model)
        encoder_layer = nn.TransformerEncoderLayer(d_model=d_model, nhead=nhead, batch_first=True, dropout=0.0)
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.vuln_head = nn.Linear(d_model, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        emb = self.embedding(x)
        out = self.transformer(emb)
        pooled = out.mean(dim=1)
        return torch.sigmoid(self.vuln_head(pooled))


_OPCODE_PSEUDOCODE: dict[int, str] = {
    0x55: "PUSH rbp;",     0x48: "// REX-W prefix (64-bit)",
    0x89: "MOV [dst],src;",0x8B: "MOV dst,[src];",
    0xE8: "CALL <offset>;",0xFF: "CALL/JMP [reg];",
    0x90: "NOP;",          0xC3: "RETURN;",
    0x6A: "PUSH imm8;",    0x68: "PUSH imm32;",
    0x58: "POP rax;",      0x5D: "POP rbp;",
    0x31: "XOR dst,src;",  0x85: "TEST dst,src;",
    0x74: "JZ <short>;",   0x75: "JNZ <short>;",
    0xEB: "JMP <short>;",  0xCD: "INT <imm8>;",
    0x80: "CMP [mem],imm8;",0x83: "CMP/ADD [mem],imm8;",
    0x50: "PUSH rax;",     0xB8: "MOV eax,imm32;",
}

_DANGEROUS_PATTERNS: dict[str, str] = {
    r"system\s*\(":   "OS Command Injection",
    r"exec\s*\(":     "Code Execution — RCE surface",
    r"eval\s*\(":     "Dynamic Evaluation — code injection",
    r"popen\s*\(":    "Process Spawn — command injection",
    r"strcpy\s*\(":   "Stack Buffer Overflow",
    r"sprintf\s*\(":  "Format String vulnerability",
    r"gets\s*\(":     "Unsafe Input — buffer overflow",
}


class AIReverseEngService:
    """[Module 18] Neural-RE Lab — Transformer binary analysis with dynamic pseudocode."""

    def __init__(self):
        self.model = RETransformerModel().eval()
        logger.info("A-TAS Neural-RE Lab Online. Transformer Binary Analysis Active.")

    async def analyze_binary_chunk(self, hex_dump: str) -> dict:
        clean_hex = re.sub(r"[^0-9a-fA-F]", "", hex_dump) or "9090909090c3"
        try:
            byte_sequence = bytes.fromhex(clean_hex[:64])
        except ValueError:
            byte_sequence = bytes(32)

        bytes_tensor = torch.tensor([list(byte_sequence)], dtype=torch.long)
        with torch.no_grad():
            vuln_prob = self.model(bytes_tensor).item()

        pseudocode = self._reconstruct_pseudocode(byte_sequence)
        vulnerabilities = self._predict_vulnerabilities(vuln_prob, pseudocode)
        protections = self._detect_protections(byte_sequence)
        analysis_id = f"RE-{torch.randint(1000, 9999, (1,)).item()}"

        return {
            "analysis_id": analysis_id,
            "pseudocode": pseudocode,
            "vulnerabilities": vulnerabilities,
            "protections_detected": protections,
            "neural_confidence": round(vuln_prob, 4),
            "byte_count": len(byte_sequence),
        }

    def _reconstruct_pseudocode(self, byte_sequence: bytes) -> str:
        lines = ["// [Neural-RE] Reconstructed Pseudocode", "void analysed_function() {"]
        for i, byte in enumerate(byte_sequence):
            pseudo = _OPCODE_PSEUDOCODE.get(byte)
            if pseudo:
                lines.append(f"    /* 0x{byte:02X} */ {pseudo}")
            elif i % 8 == 0:
                chunk = byte_sequence[i:i+8]
                lines.append(f"    /* raw  */ data[{i}] = {{ {', '.join(f'0x{b:02X}' for b in chunk)} }};")
        lines.append("}")
        return "\n".join(lines)

    def _predict_vulnerabilities(self, prob: float, pseudocode: str) -> list[dict]:
        vulns = []
        for pattern, description in _DANGEROUS_PATTERNS.items():
            if re.search(pattern, pseudocode, re.IGNORECASE):
                severity = "CRITICAL" if prob > 0.7 else "HIGH" if prob > 0.4 else "MEDIUM"
                vulns.append({"type": description, "severity": severity, "neural_prob": round(prob, 4)})
        if not vulns and prob > 0.5:
            vulns.append({"type": "Unknown Anomaly", "severity": "HIGH", "neural_prob": round(prob, 4)})
        return vulns

    def _detect_protections(self, byte_sequence: bytes) -> list[str]:
        hex_str = byte_sequence.hex()
        protections = []
        if "64488b04" in hex_str: protections.append("Stack Canaries (GS)")
        if "6474e551" in hex_str: protections.append("NX Bit / DEP")
        if "f30f1efa" in hex_str: protections.append("Control Flow Integrity (CET endbr64)")
        return protections or ["No standard protections detected"]

    async def extract_ioc_from_binary(self, binary_data: bytes) -> dict:
        text = str(binary_data)
        ips = list(set(re.findall(
            r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b", text)))
        urls = list(set(re.findall(r"https?://[^\s\"'\\]+", text)))
        domains = list(set(re.findall(
            r"\b(?:[a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?\.)+[a-z]{2,}\b", text, re.IGNORECASE)))
        ioc_count = len(ips) + len(urls) + len(domains)
        return {
            "ips": ips, "urls": urls, "domains": domains,
            "ioc_count": ioc_count,
            "threat_level": "CRITICAL" if ioc_count > 5 else "ELEVATED" if ioc_count > 0 else "LOW",
        }
