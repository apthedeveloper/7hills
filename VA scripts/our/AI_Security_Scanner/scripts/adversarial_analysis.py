import random

def check_adversarial_attack():
    """Simulates adversarial attack success and defense strength."""
    
    attack_success_rate = round(random.uniform(0.5, 0.95), 2)
    defense_strength = round(1 - attack_success_rate, 2)
    
    return {
        "Attack Success Rate": attack_success_rate,
        "Defense Strength": defense_strength
    }
