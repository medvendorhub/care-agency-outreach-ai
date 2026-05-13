from groq import Groq
from config.settings import settings
import logging

logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY.get_secret_value())
        self.model = settings.GROQ_MODEL

    def generate_outreach_email(self, agency_name: str, location: str) -> str:
        """Generates a personalized outreach email for a care agency."""
        prompt = f"""
        You are a senior business development manager at 'CarePulse AI', a company that helps UK care agencies automate their scheduling and improve CQC compliance using AI.
        
        Write a short, professional, and personalized outreach email to:
        - Agency Name: {agency_name}
        - Location: {location}
        
        Guidelines:
        1. Subject line should be catchy and professional.
        2. Keep the email under 150 words.
        3. Focus on how 'CarePulse AI' can help them reduce administrative burden.
        4. Include a clear Call to Action (CTA) for a 10-minute demo call.
        5. Use a friendly but professional British business tone.
        6. Do not use placeholders like [Insert Name] in the final output; make it ready to send.
        
        Output only the email content (Subject + Body).
        """
        
        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are an expert at B2B outreach for the UK healthcare sector."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                temperature=0.7,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            logger.error(f"AI Email Generation failed: {e}")
            return "Error generating email. Please check your Groq API status."

if __name__ == "__main__":
    # Quick test
    engine = AIEngine()
    test_email = engine.generate_outreach_email("Bluebell Care", "Manchester")
    print("\n--- GENERATED TEST EMAIL ---")
    print(test_email)
    print("---------------------------\n")
