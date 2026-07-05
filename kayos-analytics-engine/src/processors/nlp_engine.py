from transformers import BertTokenizer, BertForSequenceClassification
import torch
import torch.nn.functional as F

class KayosNLP:
    def __init__(self):
        # Initializing the model and tokenizer
        self.tokenizer = BertTokenizer.from_pretrained('ProsusAI/finbert')
        self.model = BertForSequenceClassification.from_pretrained('ProsusAI/finbert')
        self.labels = ["positive", "negative", "neutral"]

    def get_sentiment_score(self, text: str):
        # 1. Tokenize
        inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True)
        
        # 2. Inference
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        probs = F.softmax(outputs.logits, dim=-1).detach().numpy()[0]
        
        sentiment_score = (probs[0] * 1) + (probs[1] * -1)
        
        return {
            "score": round(float(sentiment_score), 4),
            "label": self.labels[torch.argmax(outputs.logits)],
            "confidence": round(float(max(probs)), 2)
        }
if __name__ == "__main__":
    nlp = KayosNLP()
    print(nlp.get_sentiment_score("Infosys shares surge after beating revenue estimates"))