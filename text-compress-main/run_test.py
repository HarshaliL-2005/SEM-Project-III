from transformers import pipeline
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os
import webbrowser

# Load summarization model
print("⏳ Loading summarizer model... (first time may take a while)")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
print("✅ Model loaded!\n")

print("=== Text Compression Tool ===")
print("Choose mode:")
print("1. Compress ALL text together")
print("2. Compress EACH paragraph separately")
mode = input("Enter 1 or 2: ").strip()

print("\nEnter/paste the text (Press ENTER twice when done):")

# Collect multi-line input (supports multiple paragraphs)
lines = []
empty_count = 0
while True:
    try:
        line = input()
        if line.strip() == "":
            empty_count += 1
            if empty_count == 2:  # two ENTERs in a row → stop
                break
            else:
                lines.append("")  # keep single blank line as paragraph break
        else:
            empty_count = 0
            lines.append(line)
    except EOFError:
        break

# Reconstruct text with paragraph breaks
text = "\n".join(lines)

def save_to_pdf(filename, content):
    """Save given content to a nicely formatted PDF file."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("📄 Text Summary", styles["Title"]))
    story.append(Spacer(1, 12))

    for line in content.split("\n"):
        if line.strip():
            story.append(Paragraph(line, styles["Normal"]))
            story.append(Spacer(1, 8))

    doc.build(story)

def open_pdf(filename):
    """Open PDF after saving."""
    pdf_path = os.path.abspath(filename)
    webbrowser.open_new(pdf_path)

if mode == "1":
    # Mode 1: Summarize all text together
    summary = summarizer(text, max_length=300, min_length=80, do_sample=False)
    result = summary[0]['summary_text']

    print("\n✅ Compressed text (all together):")
    print(result)

    # Save summary to text file
    with open("summary.txt", "w", encoding="utf-8") as f:
        f.write(result)

    # Save summary to PDF
    save_to_pdf("summary.pdf", result)

    print("\n💾 Summary saved to summary.txt and summary.pdf")
    open_pdf("summary.pdf")

elif mode == "2":
    # Mode 2: Summarize each paragraph separately
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    all_summaries = []

    print("\n✅ Compressed text (paragraph by paragraph):")
    for i, paragraph in enumerate(paragraphs, start=1):
        summary = summarizer(paragraph, max_length=200, min_length=50, do_sample=False)
        result = f"Paragraph {i}: {summary[0]['summary_text']}"
        print(f"\n{result}")
        all_summaries.append(result)

    final_text = "\n\n".join(all_summaries)

    # Save all summaries in one text file
    with open("summary.txt", "w", encoding="utf-8") as f:
        f.write(final_text)

    # Save to PDF also
    save_to_pdf("summary.pdf", final_text)

    print("\n💾 All summaries saved to summary.txt and summary.pdf")
    open_pdf("summary.pdf")

else:
    print("❌ Invalid choice. Please run again and select 1 or 2.")
