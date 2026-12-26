from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(r"d:\PersonalWorkspace\SK_Portfolio\portfolio\assets\pdf")


def render_and_measure(html_name: str, pdf_name: str) -> None:
    html = ROOT / html_name
    out = ROOT / pdf_name
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 816, "height": 1056})
        page.goto(html.resolve().as_uri(), wait_until="networkidle")
        page.emulate_media(media="print")
        metrics = page.evaluate(
            """() => {
              const jobs = document.querySelectorAll('.job');
              const lastJob = jobs[jobs.length - 1].getBoundingClientRect();
              const projects = document.querySelector('.page-break');
              const lang = document.querySelector('.lang-line').getBoundingClientRect();
              const titles = [...document.querySelectorAll('.section-title')].map(el => ({
                text: el.textContent.trim(),
                marginTop: getComputedStyle(el).marginTop,
                marginBottom: getComputedStyle(el).marginBottom
              }));
              return {
                page1End: Math.round(lastJob.bottom + scrollY),
                page2Start: Math.round(projects.getBoundingClientRect().top + scrollY),
                page2H: Math.round((lang.bottom + scrollY) - (projects.getBoundingClientRect().top + scrollY)),
                bodyPad: getComputedStyle(document.querySelector('.body')).padding,
                titles
              };
            }"""
        )
        page.pdf(
            path=str(out),
            format="Letter",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        browser.close()
    reader = PdfReader(str(out))
    print("===", html_name, "pages", len(reader.pages), "===")
    print(metrics)
    for i, pg in enumerate(reader.pages, 1):
        lines = [ln for ln in (pg.extract_text() or "").splitlines() if ln.strip()]
        print(f"page {i} first:", lines[0] if lines else "")
        print(f"page {i} last:", lines[-1] if lines else "")


if __name__ == "__main__":
    render_and_measure("resume-design.html", "_print-check.pdf")
    render_and_measure("resume-ats.html", "_print-check-ats.pdf")
