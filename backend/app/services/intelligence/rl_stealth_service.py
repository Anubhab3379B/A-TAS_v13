import random
import numpy as np
from loguru import logger

class StealthRLService:
    """
    [Module 9] RL Stealth Tuning Engine.
    Uses a simplified Deep Q-Network (DQN) approach to optimize stealth metrics.
    State: [DetectionRisk, MissionProgress, SignalNoise]
    Actions: [IncreaseJitter, DecreaseJitter, SwitchMasq, Maintain]
    """
    def __init__(self):
        self.q_table = {} # State-Action mappings
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.epsilon = 0.1 # Exploration rate
        logger.info("A-TAS RL Stealth Tuning Engine Online. Initializing DQN policies...")

    def get_optimal_action(self, state: tuple):
        """Selects the best stealth adjustment action based on current state."""
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0, 0.0] # 4 actions

        if random.random() < self.epsilon:
            return random.randint(0, 3) # Explore
        
        return np.argmax(self.q_table[state]) # Exploit

    def update_policy(self, state: tuple, action: int, reward: float, next_state: tuple):
        """Updates the RL policy based on mission outcome reward (Stealth Score)."""
        if next_state not in self.q_table:
            self.q_table[next_state] = [0.0, 0.0, 0.0, 0.0]

        best_next_action = np.max(self.q_table[next_state])
        current_q = self.q_table[state][action]
        
        # Q-Learning Update
        new_q = current_q + self.learning_rate * (reward + self.discount_factor * best_next_action - current_q)
        self.q_table[state][action] = new_q
        
        logger.debug(f"RL Policy Update: State {state} -> Action {action}. New Q-Value: {new_q:.4f}")

    def generate_tactical_adjustment(self, detection_risk: float, noise_level: float):
        """Main interface for Agentic Bit to request real-time stealth tuning."""
        state = (round(detection_risk, 1), round(noise_level, 1))
        action_idx = self.get_optimal_action(state)
        
        actions = ["INC_JITTER", "DEC_JITTER", "ROT_MASQ", "MAINTAIN"]
        chosen_action = actions[action_idx]
        
        logger.info(f"RL stealth tuner recommending: {chosen_action} for state {state}")
        return chosen_action
