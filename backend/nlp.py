from transformers import pipeline

sentiment_classifier = pipeline(
    "sentiment-analysis",
    model = 'cardiffnlp/twitter-roberta-base-sentiment-latest'
)

zero_shot = pipeline(
    'zero-shot-classification',
    model='facebook/bart-large-mnli'
)

COMPLAINT_TYPES = [
    'delivery delay',
    'fuel quality issue',
    'driver behavior',
    'billing error',
    'quantity mismatch',
    'general complaint'
]

URGENCY_KEYWORDS = [
    'urgent', 'immediately', 'lawsuit', 'legal', 'never again',
    'terrible', 'dangerous', 'accident', 'police', 'fire',
    'fraud', 'scam', 'stolen', 'cheat', 'furious', 'demand refund'
]

def get_sentiment(text):
    result = sentiment_classifier(text[:1000])[0]
    label = result['label'].lower()
    score = result['score']
    return label, score

def classify_complaint(text):
    result = zero_shot(text[:1000], candidate_labels=COMPLAINT_TYPES)
    return result['labels'][0], result['scores'][0]

def compute_urgency(text, sentiment_label, sentiment_score):
    text_lower = text.lower()
    urgency_score = sum(1 for keyword in URGENCY_KEYWORDS if keyword in text_lower)
    keyword_boost = min(urgency_score * 0.15, 0.5)
    base_score = sentiment_score if sentiment_label == 'negative' else 0.2
    raw_score = base_score + keyword_boost
    return min(round(raw_score, 2), 1.0)

def run_pipeline(text):
    sentiment_label, sentiment_score = get_sentiment(text)
    complaint_type, type_score = classify_complaint(text)
    urgency_score = compute_urgency(text, sentiment_label, sentiment_score)

    return {
        'sentiment': sentiment_label,
        'complaint_type': complaint_type,
        'urgency_score': urgency_score
    }
 