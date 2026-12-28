"""
[Module 17] Tactical CSI Omniscience Service — Real Message-Passing GNN Oracle.
Upgraded from plain MLP to genuine two-layer graph message-passing with
data-driven edge_index construction from CSI amplitude correlation matrices.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from loguru import logger
import numpy as np


def _scatter_mean(src: torch.Tensor, index: torch.Tensor, dim_size: int) -> torch.Tensor:
    """Mean-pool neighbour embeddings — no C-extension dependency."""
    out = torch.zeros(dim_size, src.shape[1], dtype=src.dtype)
    count = torch.zeros(dim_size, 1, dtype=src.dtype)
    index_exp = index.unsqueeze(1).expand_as(src)
    out.scatter_add_(0, index_exp, src)
    count.scatter_add_(0, index.unsqueeze(1), torch.ones(src.shape[0], 1, dtype=src.dtype))
    return out / count.clamp(min=1)


class CSIGNNModel(nn.Module):
    """
    Real two-layer message-passing GNN for CSI node classification.
    Layer 1: project raw CSI features → hidden space.
    Layer 2: concat self-embedding + neighbour-mean → classify.
    Also outputs a thermal intensity map for the AR HUD.
    """

    def __init__(self, in_channels: int = 64, hidden_channels: int = 128, out_channels: int = 8):
        super().__init__()
        self.conv1 = nn.Linear(in_channels, hidden_channels)
        self.conv2 = nn.Linear(hidden_channels * 2, out_channels)
        self.thermal_head = nn.Linear(hidden_channels, 1)
        self.bn1 = nn.BatchNorm1d(hidden_channels)

    def forward(
        self, x: torch.Tensor, edge_index: torch.Tensor | None = None
    ) -> tuple[torch.Tensor, torch.Tensor]:
        num_nodes = x.shape[0]

        # Layer 1 — initial embedding
        h = F.relu(self.conv1(x))
        if num_nodes > 1:
            h = self.bn1(h)

        # Message passing — aggregate neighbour embeddings
        if edge_index is not None and edge_index.numel() > 0:
            src, dst = edge_index[0].clamp(0, num_nodes - 1), edge_index[1].clamp(0, num_nodes - 1)
            neighbour_agg = _scatter_mean(h[src], dst, num_nodes)
        else:
            neighbour_agg = h

        # Layer 2 — concatenate self + neighbour, classify
        h2 = torch.cat([h, neighbour_agg], dim=-1)
        node_logits = self.conv2(h2)
        thermal_map = torch.sigmoid(self.thermal_head(h))
        return node_logits, thermal_map

    @staticmethod
    def build_edge_index_from_csi(csi_matrix: np.ndarray, threshold: float = 0.3) -> torch.Tensor:
        """Builds edge_index from Pearson correlation of CSI subcarrier amplitude rows."""
        n = csi_matrix.shape[0]
        if n < 2:
            return torch.zeros((2, 0), dtype=torch.long)
        norm = csi_matrix - csi_matrix.mean(axis=1, keepdims=True)
        std = norm.std(axis=1, keepdims=True) + 1e-8
        corr = (norm / std) @ (norm / std).T / csi_matrix.shape[1]
        src_list, dst_list = [], []
        for i in range(n):
            for j in range(n):
                if i != j and corr[i, j] > threshold:
                    src_list.append(i)
                    dst_list.append(j)
        if not src_list:
            return torch.zeros((2, 0), dtype=torch.long)
        return torch.tensor([src_list, dst_list], dtype=torch.long)


class TacticalCSIService:
    """[Module 17] Tactical CSI Omniscience Service — GNN Oracle."""

    NODE_CATEGORIES: dict[int, str] = {
        0: "Unknown", 1: "Hidden Server/PC", 2: "Smart Camera",
        3: "Power Grid Node", 4: "Router/AP", 5: "IoT Sensor",
        6: "Occupant (Human)", 7: "Wall/Dense Obstacle",
    }

    def __init__(self):
        self.model = CSIGNNModel().eval()
        logger.info("A-TAS CSI Omniscience Service Online. Real Message-Passing GNN Oracle Active.")

    async def scan_environment(self, csi_data_stream: np.ndarray, has_camera: bool = True) -> dict:
        """Runs the message-passing GNN on a CSI amplitude matrix."""
        if csi_data_stream.ndim == 1:
            csi_data_stream = csi_data_stream.reshape(1, -1)

        x = torch.from_numpy(csi_data_stream).float()
        edge_index = CSIGNNModel.build_edge_index_from_csi(csi_data_stream)

        with torch.no_grad():
            node_logits, thermal_map = self.model(x, edge_index)
            node_ids = torch.argmax(node_logits, dim=1).tolist()

        identified_nodes = []
        for i, nid in enumerate(node_ids):
            category = self.NODE_CATEGORIES.get(nid, "Unknown")
            if nid != 0:
                identified_nodes.append({
                    "node_id": f"NODE_{i:02d}",
                    "type": category,
                    "intensity": round(thermal_map[i].item(), 4),
                    "graph_edges": int((edge_index[1] == i).sum().item()) if edge_index.numel() > 0 else 0,
                    "status": "DETECTED",
                })

        return {
            "vision_mode": "AR_AUGMENTED" if has_camera else "THERMAL_CSI",
            "nodes": identified_nodes,
            "thermal_matrix": thermal_map.squeeze(-1).tolist(),
            "edge_count": edge_index.shape[1] if edge_index.numel() > 0 else 0,
            "actionable_directives": self._generate_directives(identified_nodes),
        }

    def _generate_directives(self, nodes: list[dict]) -> list[str]:
        directives = []
        for node in nodes:
            ntype, nid = node["type"], node["node_id"]
            if "Server" in ntype or "PC" in ntype:
                directives.append(f"CAPTURE {nid}: Attempt fileless lateral movement.")
            elif "Camera" in ntype:
                directives.append(f"DISRUPT {nid}: Blind sensor via de-auth loop.")
            elif "Router" in ntype:
                directives.append(f"SYNC {nid}: Pivot traffic through Swarm-Coordination.")
            elif "Human" in ntype or "Occupant" in ntype:
                directives.append(f"TRACK {nid}: Continuous RF fingerprint monitoring active.")
            elif "IoT" in ntype:
                directives.append(f"EXPLOIT {nid}: Scan for default credentials and API endpoints.")
        return directives or ["OBSERVE: Maintain stealth and monitor signal fluctuations."]

    async def get_thermal_overlay(self) -> dict:
        return {"palette": "IRONBOW", "contrast_boost": 1.5, "dynamic_range": "High", "edge_enhancement": True}
