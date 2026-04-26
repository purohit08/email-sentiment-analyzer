"""
Email Sentiment Analyzer
Reads emails from a text file, analyzes sentiment using VADER and TextBlob,
saves results to CSV, and optionally commits to GitHub.
"""

import os
import re
import subprocess
import pandas as pd
from datetime import datetime
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob


# ---------- CONFIG ----------
INPUT_FILE = "emails/email_input.txt"
OUTPUT_FILE = "results/analysis_results.csv"
REPORT_FILE = "results/analysis_report.md"
AUTO_COMMIT = True  # Set False if you don't want auto-commit
COMMIT_MESSAGE = f"Sentiment analysis run - {datetime.now().strftime('%Y-%m-%d %H:%M')}"


# ---------- READ EMAILS ----------
def read_emails(file_path):
    """Parse multiple emails separated by ===EMAIL_START=== / ===EMAIL_END==="""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = r"===EMAIL_START===(.*?)===EMAIL_END==="
    emails = re.findall(pattern, content, re.DOTALL)
    return [email.strip() for email in emails]


# ---------- SENTIMENT ANALYSIS ----------
def analyze_sentiment(text):
    """Run both VADER and TextBlob analysis."""
    analyzer = SentimentIntensityAnalyzer()
    vader = analyzer.polarity_scores(text)

    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity

    compound = vader["compound"]
    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "sentiment": label,
        "vader_compound": round(compound, 3),
        "vader_positive": round(vader["pos"], 3),
        "vader_neutral": round(vader["neu"], 3),
        "vader_negative": round(vader["neg"], 3),
        "textblob_polarity": round(polarity, 3),
        "textblob_subjectivity": round(subjectivity, 3),
    }


# ---------- EXTRACT METADATA ----------
def extract_metadata(email_text):
    """Pull From and Subject lines if present."""
    sender_match = re.search(r"From:\s*(.+)", email_text)
    subject_match = re.search(r"Subject:\s*(.+)", email_text)
    sender = sender_match.group(1).strip() if sender_match else "Unknown"
    subject = subject_match.group(1).strip() if subject_match else "No Subject"
    return sender, subject


# ---------- BUILD REPORT ----------
def build_report(results):
    """Create a markdown report."""
    lines = [
        "# Email Sentiment Analysis Report",
        f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"\n**Total Emails Analyzed:** {len(results)}\n",
        "---\n",
    ]
    for i, r in enumerate(results, 1):
        lines.append(f"## Email {i}")
        lines.append(f"- **From:** {r['sender']}")
        lines.append(f"- **Subject:** {r['subject']}")
        lines.append(f"- **Sentiment:** {r['sentiment']}")
        lines.append(f"- **VADER Compound:** {r['vader_compound']}")
        lines.append(f"- **TextBlob Polarity:** {r['textblob_polarity']}")
        lines.append(f"- **Subjectivity:** {r['textblob_subjectivity']}\n")
    return "\n".join(lines)


# ---------- GIT COMMIT ----------
def git_commit_and_push(message):
    """Stage, commit, and push results to GitHub."""
    try:
        subprocess.run(["git", "add", "results/"], check=True)
        subprocess.run(["git", "commit", "-m", message], check=True)
        subprocess.run(["git", "push"], check=True)
        print("✅ Successfully pushed results to GitHub.")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Git operation failed: {e}")
        print("   (This is normal if there are no changes or git isn't set up yet.)")


# ---------- MAIN ----------
def main():
    print("📧 Reading emails...")
    emails = read_emails(INPUT_FILE)
    print(f"   Found {len(emails)} email(s).\n")

    results = []
    for idx, email in enumerate(emails, 1):
        sender, subject = extract_metadata(email)
        scores = analyze_sentiment(email)

        result = {
            "email_id": idx,
            "sender": sender,
            "subject": subject,
            **scores,
            "analyzed_at": datetime.now().isoformat(timespec="seconds"),
        }
        results.append(result)

        print(f"Email {idx}: {sender}")
        print(f"   Subject: {subject}")
        print(f"   Sentiment: {scores['sentiment']} (compound={scores['vader_compound']})")
        print(f"   Subjectivity: {scores['textblob_subjectivity']}\n")

    # Save CSV
    df = pd.DataFrame(results)
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"💾 Saved CSV: {OUTPUT_FILE}")

    # Save Markdown report
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(build_report(results))
    print(f"📝 Saved report: {REPORT_FILE}")

    # Git commit
    if AUTO_COMMIT:
        print("\n🚀 Committing to GitHub...")
        git_commit_and_push(COMMIT_MESSAGE)


if __name__ == "__main__":
    main()