# AI Email Auto-Reply

A Python and Streamlit application that uses Google Gemini to classify customer emails, identify catalog products, validate quantities against stock, and draft human-reviewable customer support replies.

The app provides an interactive inbox, a free-form email composer, and an in-session history for saving or downloading draft replies.

> **Human review is required:** generated replies are drafts, not final customer responses. Stock and product checks are safeguards, but they do not replace employee review.

## Features

- Categorizes emails as **Order**, **Product question**, **Recommendation**, **Shipping**, **Return**, or **Other**
- Extracts product IDs and explicitly stated quantities using Gemini structured output
- Checks extracted IDs against `data/products_clean.csv`
- Identifies out-of-stock items and quantity/stock mismatches
- Flags returns and replies that mention refunds, replacements, or discounts
- Generates replies in the customer's language
- Supports a sample-email inbox and a paste-your-own-email workflow
- Saves reply history during the Streamlit session
- Downloads individual replies as text or complete history as CSV

## How It Works

```text
Customer email
      │
      ▼
Streamlit UI (app.py)
      │
      ▼
Gemini prompt + product catalog (main.py)
      │
      ├── category
      ├── product IDs
      ├── quantities
      └── draft reply
      ▼
Python validation
      │
      ├── unknown product IDs
      ├── stock availability
      ├── quantity limits
      └── sensitive response types
      ▼
Editable draft + warnings
```

Gemini receives the full product catalog and uses a JSON response schema. Python then validates the generated product IDs and quantities against the local CSV data rather than trusting the model result.

## Tech Stack

- Python 3.11+
- Streamlit
- pandas
- Google Gen AI SDK (`google-genai`)
- python-dotenv
- Google Gemini API

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/ehti-shigri/email-auto-reply.git
cd email-auto-reply
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

- macOS/Linux:

  ```bash
  source .venv/bin/activate
  ```

- Windows:

  ```powershell
  .venv\Scripts\activate
  ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini

Create a `.env` file in the repository root:

```dotenv
GEMINI_API_KEY=your_google_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
STORE_NAME=our outdoor gear store
```

`GEMINI_API_KEY` is required. `GEMINI_MODEL` and `STORE_NAME` are optional and fall back to the values in `config.py`.

To use Streamlit Community Cloud or Streamlit Secrets instead, configure:

```toml
GEMINI_API_KEY = "your_google_gemini_api_key"
GEMINI_MODEL = "gemini-3.5-flash-lite"
STORE_NAME = "our outdoor gear store"
```

### 5. Run the app

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, normally <http://localhost:8501>.

## Running the Pipeline from the Terminal

To process the first five sample emails without the web interface:

```bash
python main.py
```

## Using the App

### Inbox

Select a sample email from `data/emails_clean.csv`, generate a draft, and review all warnings and product details.

### Write an Email

Paste a new customer email and generate a draft based on the current catalog.

### History

Save edited replies to the current Streamlit session and either download a reply as text or export the full history as CSV.

History is stored in Streamlit session state and is cleared when the session ends or the history is cleared in the app.

## Project Structure

```text
.
├── app.py                       # Streamlit interface and session history
├── main.py                      # Gemini pipeline and post-generation validation
├── config.py                    # Environment configuration and data paths
├── requirements.txt             # Python dependencies
├── data/
│   ├── products_clean.csv       # Product catalog and inventory
│   └── emails_clean.csv         # Sample customer emails
└── .devcontainer/
    └── devcontainer.json       # VS Code/Codespaces development setup
```

## Data Format

### Product catalog

`data/products_clean.csv` contains the fields used by the application:

| Field | Description |
|---|---|
| `product_id` | Stable catalog identifier |
| `name` | Product name |
| `category` | Product category |
| `description` | Catalog description |
| `stock` | Available quantity |
| `price` | Product price |

To use your own catalog, replace the CSV with the same required columns and keep product IDs unique and consistent.

### Sample emails

`data/emails_clean.csv` contains sample inbox messages with fields such as `email_id`, `subject`, `message`, and `language`.

## Configuration Reference

| Variable | Required | Default | Purpose |
|---|---:|---|---|
| `GEMINI_API_KEY` | Yes | None | Authenticates requests to Google Gemini |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` | Gemini model used for generation |
| `STORE_NAME` | No | `our outdoor gear store` | Store identity used in the system instruction |

The API key is never read from a source file checked into the repository.

## Safety and Limitations

- Generated replies are drafts and must be reviewed before sending.
- Gemini can misinterpret free-form email text, even when the response format is structured.
- Python validates known IDs and quantities but does not verify customer identity or order eligibility.
- The application does not send emails or place orders.
- The configured model name should be verified against your Google Gemini account because model availability can change.
- Product, pricing, shipping, refund, and return decisions should be governed by your store's real policies.

## GitHub Codespaces / Dev Container

The repository includes a Python 3.11 dev container. Codespaces runs `app.py` automatically, forwards port `8501`, and opens the application preview.

## Troubleshooting

### `GEMINI_API_KEY is missing`

Ensure `GEMINI_API_KEY` is set in `.env`, as an environment variable, or in Streamlit Secrets.

### CSV files are missing

Run the app from the repository root so `config.py` can resolve:

```text
data/products_clean.csv
data/emails_clean.csv
```

### Gemini returns an unreadable response

The app reports JSON parsing failures if Gemini does not return valid structured data. Retry the request or confirm that the selected model supports the configured structured output features.

### The app starts but cannot load the pipeline

Check the Streamlit error panel for missing dependencies, invalid CSV columns, or an unavailable API key/model configuration.

## Contributing

Contributions are welcome. Useful improvements include tests, stronger prompt evaluation, persistent storage, authentication, email-provider integration, and CI checks.

Before submitting a pull request:

1. Create a focused branch.
2. Test both the terminal pipeline and Streamlit app.
3. Verify behavior with valid and out-of-stock products.
4. Never commit API keys or personal customer data.

## Security

Do not publish API keys, customer emails, or private order data. Use environment variables or Streamlit Secrets for credentials, and add your own authentication and retention controls before processing real customer messages.
