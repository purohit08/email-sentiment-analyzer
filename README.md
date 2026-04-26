# Email Sentiment Analyzer

Analyzes the sentiment of emails stored in a text file using VADER and TextBlob,
then commits the results to GitHub automatically.

## Setup
1. `python -m venv venv`
2. Activate the venv
3. `pip install -r requirements.txt`
4. `python -m textblob.download_corpora`

## Usage
1. Add your emails to `emails/email_input.txt` between `===EMAIL_START===` and `===EMAIL_END===` markers
2. Run `python sentiment_analyzer.py`
3. Results saved to `results/`