import threading
from transformers import pipeline
import torch

class AIEngine:
    def __init__(self):
        self.summarizer = None
        self.sentiment_analyzer = None
        self.qa_pipeline = None
        self.generator = None
        self.classifier = None
        self.device = 0 if torch.cuda.is_available() else -1
        print(f"AI Engine initializing on device: {'GPU' if self.device == 0 else 'CPU'}")

    def load_classifier(self):
        if not self.classifier:
            print("Loading Classifier model...")
            self.classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli", device=self.device)

    def load_summarizer(self):
        if not self.summarizer:
            print("Loading Summarization model...")
            # Using a smaller, efficient model for local use
            self.summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6", device=self.device)

    def load_sentiment(self):
        if not self.sentiment_analyzer:
            print("Loading Sentiment model...")
            self.sentiment_analyzer = pipeline("sentiment-analysis", device=self.device)

    def load_qa(self):
        if not self.qa_pipeline:
            print("Loading QA model...")
            # Good for answering questions based on context
            self.qa_pipeline = pipeline("question-answering", model="deepset/roberta-base-squad2", device=self.device)

    def load_generator(self):
        if not self.generator:
            print("Loading Generator model...")
            # Using DialoGPT as requested for chat, or Zephyr if resources allow (sticking to DialoGPT for speed/size balance in this demo)
            self.generator = pipeline("text-generation", model="microsoft/DialoGPT-medium", device=self.device)

    def summarize_text(self, text, max_length=130, min_length=30):
        self.load_summarizer()
        # Truncate text to fit model max input roughly
        return self.summarizer(text[:1024 * 4], max_length=max_length, min_length=min_length, do_sample=False)[0]['summary_text']

    def analyze_sentiment(self, text):
        self.load_sentiment()
        return self.sentiment_analyzer(text[:512])[0]

    def answer_question(self, question, context):
        self.load_qa()
        return self.qa_pipeline(question=question, context=context)['answer']

    def chat(self, user_input):
        self.load_generator()
        # DialoGPT is conversational
        response = self.generator(user_input, max_length=1000, pad_token_id=50256)
        return response[0]['generated_text']

    def suggest_searches(self, text):
        self.load_summarizer()
        # Get a very short summary to identify the topic
        summary = self.summarizer(text[:2000], max_length=30, min_length=5, do_sample=False)[0]['summary_text']
        
        # Simple heuristic for "related searches" based on the summary
        # In a real scenario, we might use a text generation model to "generate related queries"
        # but for stability and speed without loading another massive model, we'll derive it from the summary.
        keywords = [w for w in summary.split() if len(w) > 4]
        suggestions = [
            f"search for {summary}",
            f"news about {' '.join(keywords[:3])}",
            f"images of {' '.join(keywords[:3])}",
            f"history of {' '.join(keywords[:2])}"
        ]
        return suggestions

    def categorize_text(self, text, candidate_labels=["Technology", "News", "Sports", "Entertainment", "Science", "Education", "Finance"]):
        self.load_classifier()
        # Truncate for speed
        result = self.classifier(text[:1024], candidate_labels)
        return result['labels'][0]

