import csv
import random
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

random.seed(42)


INTENT_EXAMPLES = {
    "PAYMENT_FAILURE": [
        "Investigate failed transactions",
        "Why are payments failing",
        "Show unsuccessful payments",
        "Identify payment errors",
        "Analyze payment gateway failures",
        "Find declined transactions",
        "Check transaction failure reasons",
        "Show payment timeout incidents",
        "Investigate bank declined payments",
        "Find payment processing issues",
        "Analyze unsuccessful UPI payments",
        "Check payment error codes",
        "Find why transactions were rejected",
        "Review failed card payments",
        "Identify payment system problems"
    ],

    "REVENUE_ANALYSIS": [
        "Analyze business revenue",
        "Show monthly revenue growth",
        "Calculate total revenue",
        "Compare revenue across months",
        "Show sales performance",
        "Analyze income trends",
        "Review business earnings",
        "Show daily sales trends",
        "Compare financial performance",
        "Calculate average transaction value",
        "Analyze revenue by payment method",
        "Identify revenue growth patterns",
        "Show highest earning periods",
        "Review total sales amount",
        "Analyze changes in revenue"
    ],

    "RISK_ANALYSIS": [
        "Find suspicious transactions",
        "Investigate fraudulent payments",
        "Show high risk transactions",
        "Detect unusual payment activity",
        "Review potential fraud cases",
        "Identify risky transactions",
        "Check abnormal transaction patterns",
        "Analyze transaction risk scores",
        "Show flagged payments",
        "Investigate suspicious activity",
        "Review payment security risks",
        "Find potentially fraudulent activity",
        "Identify abnormal payments",
        "Check high risk payment activity",
        "Analyze suspicious transaction behaviour"
    ],

    "CUSTOMER_ANALYSIS": [
        "Analyze customer spending",
        "Show our top customers",
        "Find highest spending customers",
        "Analyze customer behaviour",
        "Identify frequent customers",
        "Show customer transaction history",
        "Compare customer spending patterns",
        "Review customer purchase activity",
        "Find most valuable customers",
        "Analyze customer engagement",
        "Show customer payment preferences",
        "Identify repeat customers",
        "Review customer activity",
        "Calculate spending per customer",
        "Find customers with most transactions"
    ],

    "REPORT_GENERATION": [
        "Generate a financial report",
        "Export transaction data",
        "Prepare a monthly report",
        "Download transaction summary",
        "Create a business performance report",
        "Generate a payment report",
        "Export financial records",
        "Prepare an executive summary",
        "Download revenue report",
        "Create a transaction spreadsheet",
        "Generate a customer report",
        "Export business analytics",
        "Prepare a financial statement",
        "Create a downloadable report",
        "Download financial summary"
    ],

    "GENERAL_OVERVIEW": [
        "Show my dashboard",
        "Display business overview",
        "Show overall performance",
        "Open the main workspace",
        "Show all key metrics",
        "Display general analytics",
        "Give me a business summary",
        "Open the default dashboard",
        "Show overall transaction statistics",
        "Display key performance indicators",
        "Show the main dashboard",
        "Review overall business activity",
        "Give me a quick overview",
        "Show general business information",
        "Reset my workspace"
    ]
}


PREFIXES = [
    "",
    "Please ",
    "Can you ",
    "I want to ",
    "Help me ",
    "Could you "
]

SUFFIXES = [
    "",
    " today",
    " this week",
    " this month",
    " for the last 30 days",
    " right now"
]


def create_dataset():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    rows = []

    for intent, examples in INTENT_EXAMPLES.items():

        for index, example in enumerate(examples):

            group_id = f"{intent}_{index:02d}"

            variations = {example}

            for prefix in PREFIXES:
                for suffix in SUFFIXES:

                    text = (
                        prefix
                        + example.lower()
                        + suffix
                    ).strip()

                    variations.add(text)

            for text in sorted(variations):

                rows.append({
                    "text": text,
                    "intent": intent,
                    "group_id": group_id
                })

    random.shuffle(rows)

    output_file = DATA_DIR / "intents.csv"

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "text",
                "intent",
                "group_id"
            ]
        )

        writer.writeheader()
        writer.writerows(rows)

    print("NLP dataset created successfully!")
    print(f"Total examples: {len(rows)}")
    print(f"Intent classes: {len(INTENT_EXAMPLES)}")
    print(f"Dataset: {output_file}")


if __name__ == "__main__":
    create_dataset()