from loguru import logger
import subprocess
import os

class CryptanalysisService:
    """
    [Module 12] Cryptanalysis Service.
    Orchestrates Hashcat (GPU-based) and John the Ripper (CPU-based) for 
    automated hash cracking and dictionary attacks.
    """
    def __init__(self):
        self.wordlists_dir = "tactical_wordlists"
        os.makedirs(self.wordlists_dir, exist_ok=True)
        self.hash_modes = {
            "MD5": 0,
            "SHA-1": 100,
            "SHA-256": 1400,
            "MD6": 18000,
            "RipeMD128": 6000,
            "WPA2": 2500
        }
        logger.info("A-TAS Cryptanalysis Service Online. Brute-force and logic engines ready.")

    def generate_hashcat_command(self, hash_file: str, algorithm: str = "MD5", wordlist: str = "rockyou.txt"):
        """
        Dynamically generates a hashcat command string for the AI agent.
        -m {hash_type}: Hash type mapping from self.hash_modes
        """
        hash_type = self.hash_modes.get(algorithm, 0)
        wordlist_path = os.path.join(self.wordlists_dir, wordlist)
        cmd = f"hashcat -m {hash_type} -a 0 {hash_file} {wordlist_path} --status --status-timer=60"
        logger.debug(f"Generated Hashcat Command ({algorithm}): {cmd}")
        return cmd

    def get_supported_algorithms(self):
        """Returns list of supported high-fidelity hash types."""
        return list(self.hash_modes.keys())

    def generate_john_command(self, hash_file: str, format: str = None):
        """
        Dynamically generates a John the Ripper command string for the AI agent.
        """
        format_str = f"--format={format}" if format else ""
        cmd = f"john {format_str} {hash_file} --wordlist={os.path.join(self.wordlists_dir, 'tactical_dictionary.txt')}"
        logger.debug(f"Generated JTR Command: {cmd}")
        return cmd

    def simulate_cracking_progress(self, target_hash: str):
        """
        Simulates the feedback loop for the AI agent to monitor cracking status.
        """
        import random
        progress = random.uniform(10, 95)
        eta = f"{random.randint(1, 10)} mins"
        logger.info(f"Cracking Status for {target_hash[:10]}...: {progress:.2f}% | ETA: {eta}")
        return {"progress": progress, "eta": eta, "status": "CRACKING"}

    def get_cryptanalysis_metrics(self):
        """Returns metrics for the AR HUD (Module 12 Overlay)."""
        return {
            "active_cracks": 1,
            "gpu_temp": "65C",
            "hashes_per_second": "250MH/s",
            "status": "ALL_ENGINES_NOMINAL"
        }
