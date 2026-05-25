class SimpleEmailAgent:
    def generate_email(self, subject):
        return f'''
Subject: {subject}

Dear Sir/Madam,

I am writing regarding {subject.lower()}.
Please consider this request and let me know if any further information is needed.

Thank you for your time.

Best regards,
[Your Name]
'''

if __name__ == "__main__":
    agent = SimpleEmailAgent()
    print(agent.generate_email("Request for leave due to illness"))
