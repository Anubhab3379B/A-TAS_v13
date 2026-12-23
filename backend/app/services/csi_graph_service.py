from app.services.graph_db import GraphDB
from loguru import logger

class CSIGraphService:
    """
    Knowledge Graph service for CSI physical layer relationships.
    Maps: Subcarrier -> Affects -> Positioning Accuracy, Activity -> CSI Pattern.
    """
    def __init__(self):
        self.graph_db = GraphDB()
        self._initialize_csi_ontology()

    def _initialize_csi_ontology(self):
        """
        Seeds the graph with core WiFi physical layer concepts.
        """
        concepts = [
            {"id": "RSSI", "label": "SignalStrength", "desc": "Received Signal Strength Indicator"},
            {"id": "Phase", "label": "SignalProperty", "desc": "CSI Phase information"},
            {"id": "Subcarrier", "label": "FrequencyUnit", "desc": "OFDM Subcarrier index"},
            {"id": "Multipath", "label": "PhysicalEffect", "desc": "Signal reflection interference"},
            {"id": "PathLoss", "label": "Model", "desc": "Log-distance path loss model"},
            {"id": "GNNNode", "label": "NeuralObject", "desc": "Object identified via GNN"}, # Multi-layer signal object
            {"id": "ElectronicNode", "label": "TacticalTarget", "desc": "Identified electrical/electronic node"} # Actual device
        ]
        for c in concepts:
            self.graph_db.create_node(c["label"], c)
        
        # Create relationships
        self.graph_db.create_relationship("Subcarrier", "FrequencyUnit", "Phase", "SignalProperty", "contains")
        self.graph_db.create_relationship("Multipath", "PhysicalEffect", "Phase", "SignalProperty", "distorts")
        logger.info("CSI Research Ontology initialized.")

    def get_research_insights(self, topic_id):
        """
        Retrieves multi-hop relationships for a specific CSI topic.
        """
        return self.graph_db.get_multi_hop_neighbors(topic_id, hops=2)
