from sklearn.ensemble import IsolationForest

def detect_anomalies(driver_complaint_matrix, driver_ids):
    if len(driver_ids) < 5:
        return []

    model = IsolationForest(contamination=0.1, random_state=42)
    predictions = model.fit_predict(driver_complaint_matrix)

    flagged = [
        driver_ids[i]
        for i, pred in enumerate(predictions)
        if pred == -1
    ]
    return flagged
