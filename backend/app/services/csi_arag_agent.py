from app.services.csi_rag_service import CSIRAGService
from app.services.csi_graph_service import CSIGraphService
from app.services.stt_service import STTService
from loguru import logger

class CSIARAGAgent:
    """
    Antigravity AI Agent for CSI Research.
    Orchestrates Vector search (Module 4) + Knowledge Graph (Module 3) 
    + Technical Q&A (Module 6).
    """
    def __init__(self):
        self.rag = CSIRAGService()
        self.graph = CSIGraphService()
        self.stt = STTService()
        logger.info("Antigravity CSI-ARAG Agent initialized.")

    async def answer_research_question(self, query: str, user_id: str = "research_admin"):
        """
        [Module 4 & 6] Deep-dive research question processing.
        """
        logger.info(f"CSI-ARAG Agent processing: {query}")
        
        # Stage 1: Vector-based semantic search
        vector_context = await self.rag.retrieve_context(query)
        
        # Stage 2: Graph-based relationship walk
        # Extract keywords for graph lookup (e.g., 'Phase', 'PathLoss')
        keywords = ["Phase", "PathLoss", "RSSI"]
        graph_insights = []
        for kw in keywords:
            if kw.lower() in query.lower():
                graph_insights.extend(self.graph.get_research_insights(kw))
        
        # Stage 3: Hybrid reasoning
        # Combine the physics concepts with simulation results
        answer = await self.rag.generate_research_answer(query, vector_context)
        
        return {
            "answer": answer,
            "physical_layer_insights": [g["neighbor"] for g in graph_insights[:3]],
            "sim_data_source": "01_csi_positioning.ipynb"
        }

    async def process_research_audio(self, audio_path):
        """
        [Module 2] Transcribe and index research discussions.
        """
        transcript = await self.stt.transcribe(audio_path)
        # Further processing to extract entities for Module 3
        return transcript
