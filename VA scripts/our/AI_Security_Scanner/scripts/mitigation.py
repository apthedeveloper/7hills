def generate_recommendations(data_integrity, adversarial, bias):
    """Generates security recommendations based on scan results."""
    
    recommendations = []

    if data_integrity["Missing Values"]:
        recommendations.append("🔹 Fill missing values using imputation techniques.")
    if data_integrity["Duplicate Entries"]:
        recommendations.append("🔹 Remove duplicate entries to ensure data consistency.")
    if data_integrity["Data Poisoning Detected"]:
        recommendations.append("🔹 Apply data sanitization to prevent poisoning attacks.")
    
    if adversarial["Attack Success Rate"] > 0.8:
        recommendations.append("🔹 Implement adversarial training to increase model robustness.")

    if bias["Bias Detected"]:
        recommendations.append("🔹 Use bias-mitigation techniques to improve fairness.")
    
    return recommendations
