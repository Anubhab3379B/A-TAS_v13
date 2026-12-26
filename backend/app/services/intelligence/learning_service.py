import json
import os
from loguru import logger

class TacticalLearningService:
    """
    [Module 6] Tactical Learning & Performance Optimization.
    Analyzes execution results to improve accuracy and success rates.
    Directly feeds back into the Agentic AI Coordinator.
    """
    def __init__(self):
        self.learning_db_path = "d:/Completed Projects/02_WiFi_CSI_Indoor_Positioning/data/learning/tactical_weights.json"
        os.makedirs(os.path.dirname(self.learning_db_path), exist_ok=True)
        self.knowledge_base = self._load_knowledge()
        logger.info("A-TAS Tactical Learning Service Active. Learning loop initialized.")

    def _load_knowledge(self):
        if os.path.exists(self.learning_db_path):
            with open(self.learning_db_path, 'r') as f:
                return json.load(f)
        return {"exploits": {}, "stealth_metrics": {}, "overall_accuracy": 0.0}

    def record_mission_outcome(self, target_type: str, exploit_type: str, success: bool, stealth_score: float):
        """Analyses the outcome of a mission to update internal weights."""
        logger.info(f"Recording mission data: {exploit_type} on {target_type} -> Success: {success}")
        
        # Update exploit performance
        key = f"{target_type}:{exploit_type}"
        if key not in self.knowledge_base["exploits"]:
            self.knowledge_base["exploits"][key] = {"success_count": 0, "fail_count": 0, "avg_stealth": 0.0}
        
        stats = self.knowledge_base["exploits"][key]
        if success:
            stats["success_count"] += 1
        else:
            stats["fail_count"] += 1
            
        # Moving average for stealth metrics
        stats["avg_stealth"] = (stats["avg_stealth"] + stealth_score) / 2
        
        # Calculate overall accuracy
        total_missions = sum(s["success_count"] + s["fail_count"] for s in self.knowledge_base["exploits"].values())
        total_success = sum(s["success_count"] for s in self.knowledge_base["exploits"].values())
        self.knowledge_base["overall_accuracy"] = (total_success / total_missions) if total_missions > 0 else 0.0
        
        self._save_knowledge()
        logger.info(f"A-TAS Global Accuracy Optimized: {self.knowledge_base['overall_accuracy']:.2f}")

    def get_optimized_params(self, target_type: str, exploit_type: str):
        """Provides learned parameters for a given target/exploit pair."""
        key = f"{target_type}:{exploit_type}"
        return self.knowledge_base["exploits"].get(key, {"avg_stealth": 0.5, "recommendation": "DEFAULT"})

    def _save_knowledge(self):
        with open(self.learning_db_path, 'w') as f:
            json.dump(self.knowledge_base, f, indent=4)
