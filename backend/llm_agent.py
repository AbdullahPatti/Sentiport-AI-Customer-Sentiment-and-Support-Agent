from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')
client = None
if GROQ_API_KEY:
    client = Groq(api_key=GROQ_API_KEY)

PROMPT_TEMPLATE = '''
You are a professional customer support agent for a fuel logistics company.
A customer has submitted a complaint. Write a short, empathetic, professional
response that acknowledges the issue and states the team is looking into it.
Keep the response under 100 words. Do not make any promises you cannot keep.

Complaint Type: {complaint_type}
Sentiment: {sentiment}
Complaint: {complaint_text}

Write the response now:
'''

def generate_draft(complaint_text, complaint_type, sentiment):
    prompt = PROMPT_TEMPLATE.format(
        complaint_type=complaint_type,
        sentiment=sentiment,
        complaint_text=complaint_text,
    )

    if client is not None:
        response = client.chat.completions.create(
            model='llama-3.1-8b-instant',
            messages=[{'role': 'user', 'content': prompt}],
            max_tokens=200,
        )
        return response.choices[0].message.content.strip()

    return (
        f"Thanks for reaching out. We received your {complaint_type} complaint "
        f"with a {sentiment} tone and we are reviewing it now. "
        "A member of our support team will follow up with you shortly."
    )


def generate_agent_response(user_prompt):
    prompt = (
        'You are a proactive customer support agent for a fuel logistics company. '
        'Answer conversationally and keep the response concise. '
        f'User request: {user_prompt}'
    )

    if client is not None:
        response = client.chat.completions.create(
            model='llama-3.1-8b-instant',
            messages=[{'role': 'user', 'content': prompt}],
            max_tokens=180,
        )
        return response.choices[0].message.content.strip()

    return (
        'I can help with complaint triage, draft responses, and operational follow-up. '
        'In a production system, this would call a real LLM or support assistant API.'
    )
