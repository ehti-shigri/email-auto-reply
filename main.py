"""
main.py - run the pipeline in the terminal on the first 5 emails (no website).
Use:   python main.py
(The website is app.py:  streamlit run app.py)
"""
import config
from email_engine import emails, process_email, set_api_key

if not config.GEMINI_API_KEY:
    raise SystemExit("GEMINI_API_KEY is missing. Put it in a .env file first.")
set_api_key(config.GEMINI_API_KEY)

for number, (_, row) in enumerate(emails.head(5).iterrows(), 1):
    email = f"{row['subject']}\n{row['message']}"
    result = process_email(email)

    print("\n" + "-" * 60)
    print(f"Email #{number} | Category: {result['category'].upper()} | Found by: {result['found_by']}")
    print(f"\nCustomer Email:\n{email}")
    print(f"\nReply:\n{result['reply']}")
    for warning in result["warnings"]:
        print(f"\n WARNING: {warning}")
    print("-" * 60)
