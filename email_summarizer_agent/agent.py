from transformers import pipeline
import spacy

class EmailSummarizerAgent:

    def __init__(self):
        self.summarizer = pipeline(
            "summarization",
            model="facebook/bart-large-cnn"
        )
        self.nlp = spacy.load("en_core_web_sm")

        self.tools = {
            "summarize": self.summarize,
            "extract_actions": self.extract_actions,
            "detect_priority": self.detect_priority,
        }

    def plan(self, email_text):
        steps = []

        if len(email_text) > 300:
            steps.append("summarize")

        if any(word in email_text.lower() for word in ["please", "kindly", "action", "deadline"]):
            steps.append("extract_actions")

        if any(word in email_text.lower() for word in ["urgent", "asap", "immediately"]):
            steps.append("detect_priority")

        if "summarize" not in steps:
            steps.insert(0, "summarize")

        return steps

    def preprocess(self, text, chunk_size=500):
        words = text.split()
        return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]

    def summarize(self, text):
        chunks = self.preprocess(text)
        summaries = []

        for chunk in chunks:
            result = self.summarizer(
                chunk,
                max_length=100,
                min_length=20,
                do_sample=False
            )
            summaries.append(result[0]['summary_text'])

        return " ".join(summaries)

    def extract_actions(self, text):
        doc = self.nlp(text)
        actions = []

        for sent in doc.sents:
            if any(token.pos_ == "VERB" for token in sent):
                if any(k in sent.text.lower() for k in ["please", "kindly", "should", "need to"]):
                    actions.append(sent.text.strip())

        return actions

    def detect_priority(self, text):
        text = text.lower()

        if any(word in text for word in ["urgent", "asap", "immediately"]):
            return "High"
        elif any(word in text for word in ["delay", "issue", "problem"]):
            return "Medium"
        return "Low"

    def run(self, email_text):
        plan = self.plan(email_text)

        result = {}
        for step in plan:
            tool_fn = self.tools[step]
            result[step] = tool_fn(email_text)

        return {
            "plan": plan,
            "summary": result.get("summarize"),
            "actions": result.get("extract_actions", []),
            "priority": result.get("detect_priority", "Low")
        }
