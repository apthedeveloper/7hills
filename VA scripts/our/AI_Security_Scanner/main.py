# main.py (Entry point)
import json
from scripts.data_integrity import analyze_training_data
from scripts.adversarial_analysis import check_adversarial_attack
from scripts.model_explainability import assess_model_bias
from scripts.mitigation import generate_recommendations

def main():
    print("\U0001F50D Running AI Security Scanner...\n")
    
    print("\U0001F4CA Analyzing training data integrity...")
    data_integrity_results = analyze_training_data()
    
    print("\u26A0\uFE0F Checking for adversarial attack susceptibility...")
    adversarial_results = check_adversarial_attack()
    
    print("\U0001F9D0 Assessing model explainability & bias...")
    bias_results = assess_model_bias()
    
    print("\U0001F6E0 Generating mitigation recommendations...\n")
    recommendations = generate_recommendations(data_integrity_results, adversarial_results, bias_results)
    
    # Combine all results
    final_results = {
        "Training Data Integrity": data_integrity_results,
        "Adversarial Attack Susceptibility": adversarial_results,
        "Model Explainability & Bias": bias_results,
        "Mitigation Recommendations": recommendations
    }
    
    # Save to JSON
    with open("results.json", "w") as f:
        json.dump(final_results, f, indent=4)
    
    print("\u2705 Security analysis complete. Results saved to `results.json`.\n")
    
if __name__ == "__main__":
    main()
