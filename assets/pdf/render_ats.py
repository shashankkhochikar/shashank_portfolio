from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(__file__).with_name("resume-ats.html").resolve()
out = Path(__file__).with_name("Shashank-Khochikar-Resume-ATS.pdf").resolve()

with sync_playwright() as p:
    try:
        browser = p.chromium.launch()
    except Exception:
        browser = p.chromium.launch(channel="chrome")
    page = browser.new_page()
    page.goto(html.as_uri(), wait_until="networkidle")
    page.emulate_media(media="print")
    page.pdf(
        path=str(out),
        format="Letter",
        print_background=True,
        margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        prefer_css_page_size=True,
    )
    browser.close()

from pypdf import PdfReader

reader = PdfReader(str(out))
print("wrote", out, "size", out.stat().st_size, "pages", len(reader.pages))
print("--- extracted text ---")
for i, page in enumerate(reader.pages, 1):
    print(f"=== page {i} ===")
    print(page.extract_text() or "")
