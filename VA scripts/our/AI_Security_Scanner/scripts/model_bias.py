"""
#from art.metrics.fairness import disparate_impact
# Try this import first
#from art.defences.poisoning import ActivationDefence
#from art.defences.trainer import ActivationDefence  # If it's under trainer
#from art.defences import ActivationDefence  # If it's directly available
#from art.defences.detector import ActivationDefence  # Example if it exists here

from art.defences.detector.poison import ActivationDefence


#from art.metrics import disparate_impact_ratio

def check_model_bias(model, X_test, y_test):
    ratio = disparate_impact_ratio(model.predict(X_test), y_test)
    
    print(f"📊 Disparate Impact Ratio: {ratio}")
    
    if ratio < 0.8 or ratio > 1.25:
        print("⚠️ Possible Bias Detected!")
    return ratio

if __name__ == "__main__":
    df = load_data()
    model = load_model()

    X_test = df.iloc[:, :-1].values
    y_test = df.iloc[:, -1].values
    
    check_model_bias(model, X_test, y_test)
"""
"""
from art.defences.detector.poison import ClusteringAnalyzer

def detect_data_poisoning(model, X_test, y_test):
    """
    #Detect data poisoning using ClusteringAnalyzer.
    #Works with non-deep-learning models like RandomForest.
    #defence = ClusteringAnalyzer(model, X_test, y_test)
    
    # Run clustering analysis for poison detection
    #poison_scores = defence.analyze(max_clusters=2)
    
    #print("Poisoning Detection Scores:", poison_scores)
    #return poison_scores


import random

def assess_model_bias():
    print("🧐 Assessing model explainability & bias...")

    # Simulated checks (Replace with real fairness & bias evaluation)
    bias_detected = random.choice([True, False])
    fairness_score = round(random.uniform(0, 1), 2)  # Score between 0-1

    return {
        "Bias Detected": bias_detected,
        "Fairness Score": fairness_score
    }
