from datetime import datetime

class SEBIGuardrail:
    def __init__(self, ra_number="INH000XXXXXX"):
        self.ra_number = ra_number

    def clean_output(self, ai_text: str):
        # Replace prohibited binary terms with research signals
        cleaned = ai_text.replace("Buy", "ACCUMULATE SIGNAL")
        cleaned = cleaned.replace("Sell", "EXIT SIGNAL")
        cleaned = cleaned.replace("Hold", "MONITOR")
        return cleaned

    def get_mandatory_footer(self):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"""
---
§ MANDATORY SEBI DISCLOSURE
Generated: {now} | Kayos Analytics [Reg: {self.ra_number}]
This is an AI-generated research report for informational purposes only. 
It does NOT constitute investment advice. Past performance is not indicative 
of future results. Investors should consult a registered advisor.
---
"""