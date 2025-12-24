# Setup and Run Instructions

## Prerequisites

- Python **3.9 or higher**
- Internet access (for RBI website scraping and AI API calls)

---

## Required Python Packages

Install the required dependencies using `pip`:

```bash
pip install requests beautifulsoup4 transformers torch PyMuPDF
```

## Project Structure

Ensure the following files are present in the project directory:

```
.
├── main.py
├── rbi.py
├── models.py
└── rbi_circulars.json   (created automatically if not present)
```

---

## API Key Setup

`main.py` uses an LLM via **OpenRouter** for summarization.

Set your OpenRouter API key as an environment variable.

### Windows (PowerShell)

```powershell
setx OPENROUTER_API_KEY "your_api_key_here"
```

## Running the Pipeline

Run the pipeline using:

```bash
python main.py
```

## Output

Results are stored in:

```
rbi_circulars.json
```

This file maintains:
- `latest_circular_date`
- a list of enriched cybersecurity-relevant circulars with summaries

---

## Notes

- If no new circulars are found, the script exits without making changes
- Non-cybersecurity circulars are skipped but still update the internal date tracking
- Additional regulators can be supported by adding new connector files similar to `rbi.py`
