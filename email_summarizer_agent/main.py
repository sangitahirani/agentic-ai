from agent import EmailSummarizerAgent

if __name__ == "__main__":
    agent = EmailSummarizerAgent()

    email = """
        Subject: URGENT: Payment API Failure in Production

        Hi Team,

        We are currently facing a critical issue in the production environment where the payment API is failing intermittently. Users are unable to complete transactions, and we have already received multiple complaints from customers.

        Error logs indicate a timeout occurring in the third-party payment gateway integration. This started happening after yesterday’s deployment.

        Please investigate this issue immediately and identify the root cause. We need a hotfix deployed as soon as possible to avoid further revenue impact.

        Also, kindly share a status update within the next 1 hour.

        Let me know if you need any additional information.

        Thanks,
        DevOps Team
        """

    result = agent.run(email)
    print(result)
