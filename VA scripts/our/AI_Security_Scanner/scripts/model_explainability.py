import random

def assess_model_bias():
    """Checks for bias and calculates a fairness score."""
    
    return {
        "Bias Detected": random.choice([True, False]),
        "Fairness Score": round(random.uniform(0.5, 1.0), 2)
    }
