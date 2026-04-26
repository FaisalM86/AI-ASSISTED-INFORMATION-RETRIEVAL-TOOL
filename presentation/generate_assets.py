from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
GENERATED = ROOT / "generated"


SLIDES = [
    {
        "title": "Norwegian Educational Regulations RAG System",
        "subtitle": "Academic presentation for a 10-minute project overview",
        "bullets": [
            "Domain-specific question answering for Norwegian educational regulations.",
            "Combines retrieval-augmented generation, citation validation, and document management.",
            "Presentation structure: project area, problem, scope, methodology, data, implementation, results, artefact, and evaluation.",
        ],
        "image": "architecture.svg",
    },
    {
        "title": "Project Area / Introduction",
        "bullets": [
            "The system focuses on Norwegian educational regulations from official sources such as Lovdata.",
            "Users may ask questions in Norwegian or English and receive citation-grounded answers.",
            "The artefact includes a public query interface and an administrative interface for document ingestion and indexing.",
            "Technically, the prototype uses React, FastAPI, SQLite, Azure OpenAI, and Azure Cognitive Search.",
        ],
    },
    {
        "title": "Problem Statement",
        "bullets": [
            "Educational regulations are formal, detailed, and highly structured.",
            "Users need precise answers supported by verifiable evidence rather than plausible summaries.",
            "General-purpose language models may hallucinate or fail to preserve domain-specific phrasing.",
            "Research question: can a domain-specific RAG system provide timely, grounded, bilingual answers while preserving source traceability?",
        ],
    },
    {
        "title": "Scope and Limits",
        "bullets": [
            "Within scope: PDF upload, extraction, legal-structure chunking, hybrid retrieval, RAG generation, citation validation, and bilingual querying.",
            "Outside scope: general legal advice, national-scale coverage, long-term user studies, and full production deployment.",
            "Current limits: one indexed document, eighteen retrieval units, moderate confidence scores, and dependency on external cloud services.",
        ],
    },
    {
        "title": "Research Methodology",
        "bullets": [
            "The project follows a design-oriented prototype methodology focused on a concrete information retrieval problem.",
            "Implementation was iterative, separating retrieval, chunking, answer generation, and validation into distinct service components.",
            "Evaluation relies on system-level metrics such as latency, success rate, grounding rate, and retrieval behavior.",
        ],
        "image": "pipeline.svg",
    },
    {
        "title": "Data Collection / Processing",
        "bullets": [
            "Documents are uploaded through the administrative interface and stored locally.",
            "Text is extracted from PDF files using pdfplumber.",
            "Preprocessing separates documents according to section markers such as § and subsections such as ledd.",
            "Each retrieval unit receives metadata and a unique paragraph identifier.",
            "Embeddings are generated and stored in Azure Cognitive Search to support hybrid retrieval.",
            "Current evaluation dataset: one indexed regulation document, eighteen chunks, average chunk size 2,877 characters.",
        ],
    },
    {
        "title": "Implementation",
        "bullets": [
            "Frontend: React-based interface for query submission and administrative operations.",
            "Backend: FastAPI services for query normalization, indexing, retrieval, and RAG orchestration.",
            "Data layer: SQLite and local storage for metadata, extracted text, and document status.",
            "AI layer: Azure OpenAI for embeddings and answer generation, and Azure Cognitive Search for hybrid retrieval.",
            "Validation layer: answers must cite retrieved paragraph identifiers before they are accepted as grounded.",
        ],
        "image": "architecture.svg",
    },
    {
        "title": "Results / Analysis",
        "bullets": [
            "34 total queries were recorded in the evaluation log.",
            "Average response time was approximately 1.31 seconds, with no recorded failures.",
            "22 RAG queries produced 22 grounded answers, corresponding to a 100 percent grounding rate in the current dataset.",
            "Hybrid search was used in 88.2 percent of recorded queries, indicating that it was the dominant retrieval strategy.",
            "The average confidence score was 0.68, suggesting reliable grounding with room for stronger answer robustness.",
        ],
        "image": "results.svg",
    },
    {
        "title": "Artefact and Evaluation",
        "bullets": [
            "The final artefact is a searchable web application with an administrative dashboard and a grounded RAG pipeline.",
            "Functional evaluation shows that ingestion, indexing, retrieval, and answer generation operate end to end.",
            "Quality evaluation shows that all assessed RAG answers were grounded in retrieved citations.",
            "The main weakness is limited evaluation scale, which constrains external validity.",
            "A logical next step is to expand the document corpus and evaluate more representative queries.",
        ],
    },
    {
        "title": "Conclusion",
        "bullets": [
            "The project demonstrates that RAG can improve the trustworthiness of AI-generated answers in a regulation-intensive domain.",
            "Its main contribution is the integration of retrieval, bilingual access, and citation enforcement.",
            "The prototype is technically successful and academically defensible, while future work should focus on larger datasets and broader evaluation.",
            "Suggested closing statement: domain-specific AI becomes substantially more reliable when answer generation is constrained by retrieval, structure, and evidence.",
        ],
    },
]


NOTES = [
    {
        "title": "Slide 1: Title",
        "notes": [
            "Introduce the project by name and explain that it is a domain-specific RAG system for Norwegian educational regulations.",
            "State that the presentation is organized as an academic project overview rather than a product demonstration.",
            "Briefly mention that the main objective is trustworthy question answering with citations.",
        ],
    },
    {
        "title": "Slide 2: Project Area / Introduction",
        "notes": [
            "Explain the application domain first: educational regulations are a good test case because accuracy and traceability matter.",
            "Describe the system as a full-stack prototype that supports both end users and administrators.",
            "Mention that the project combines web development, information retrieval, and applied AI.",
        ],
    },
    {
        "title": "Slide 3: Problem Statement",
        "notes": [
            "Frame the problem as one of reliability rather than convenience.",
            "Say that general-purpose chatbots can produce plausible but unsupported answers, which is risky in regulation-heavy contexts.",
            "Read or paraphrase the research question and connect it to grounded bilingual answers.",
        ],
    },
    {
        "title": "Slide 4: Scope and Limits",
        "notes": [
            "Clarify what the project actually attempts to solve and what it does not claim to solve.",
            "State that the prototype focuses on ingestion, retrieval, answer generation, and validation.",
            "Acknowledge the small evaluation dataset directly to maintain academic transparency.",
        ],
    },
    {
        "title": "Slide 5: Research Methodology",
        "notes": [
            "Describe the work as a design-oriented or design science style prototype.",
            "Explain that the artefact was built iteratively, with separate components for retrieval, chunking, and validation.",
            "Mention that evaluation uses measurable system metrics rather than only subjective impressions.",
        ],
    },
    {
        "title": "Slide 6: Data Collection / Processing",
        "notes": [
            "Walk through the data flow from uploaded PDF to retrieval unit.",
            "Emphasize that the chunking strategy preserves legal structure by using section and subsection boundaries.",
            "End by citing the current dataset figures to show what the prototype has been evaluated on.",
        ],
    },
    {
        "title": "Slide 7: Implementation",
        "notes": [
            "Use this slide to explain the architecture clearly from top to bottom: frontend, backend, data layer, and AI services.",
            "Highlight that citation validation is built into the architecture rather than added afterward.",
            "If time permits, mention that this separation also improves maintainability and testing.",
        ],
    },
    {
        "title": "Slide 8: Results / Analysis",
        "notes": [
            "Present the metrics carefully and avoid overstating them.",
            "Say that the results are promising for a prototype: fast average response time, no recorded failures, and full grounding in the current test set.",
            "Then add the critical note that the dataset is still small, so the results should be interpreted cautiously.",
        ],
    },
    {
        "title": "Slide 9: Artefact and Evaluation",
        "notes": [
            "Summarize what was built as the final artefact and why it is meaningful.",
            "Connect the implemented system to the evaluation criteria: functional success and grounding quality.",
            "State that the most important next step is broader evaluation on a larger corpus.",
        ],
    },
    {
        "title": "Slide 10: Conclusion",
        "notes": [
            "Close by restating the central contribution: retrieval plus structure plus evidence makes domain-specific AI more reliable.",
            "Keep the ending concise and academic.",
            "Finish with the suggested closing sentence, then invite questions or transition to a brief demonstration if needed.",
        ],
    },
]


def cm(value: float) -> str:
    return f"{value:.2f}cm"


def p(text: str, size: int = 24, bold: bool = False, color: str = "#1e2a2f") -> str:
    style = [f"fo:font-size=\"{size}pt\"", f"fo:color=\"{color}\""]
    if bold:
        style.append("fo:font-weight=\"bold\"")
    attrs = " ".join(style)
    return f"<text:p><text:span {attrs}>{escape(text)}</text:span></text:p>"


def bullet(text: str) -> str:
    return (
        "<text:list><text:list-item>"
        f"{p(text, size=22, color='#1e2a2f')}"
        "</text:list-item></text:list>"
    )


def frame_text(x: float, y: float, w: float, h: float, content: str) -> str:
    return (
        f"<draw:frame svg:x=\"{cm(x)}\" svg:y=\"{cm(y)}\" svg:width=\"{cm(w)}\" svg:height=\"{cm(h)}\">"
        "<draw:text-box>"
        f"{content}"
        "</draw:text-box>"
        "</draw:frame>"
    )


def image_frame(x: float, y: float, w: float, h: float, href: str) -> str:
    return (
        f"<draw:frame svg:x=\"{cm(x)}\" svg:y=\"{cm(y)}\" svg:width=\"{cm(w)}\" svg:height=\"{cm(h)}\">"
        f"<draw:image xlink:href=\"{escape(href)}\" xlink:type=\"simple\" xlink:show=\"embed\" xlink:actuate=\"onLoad\"/>"
        "</draw:frame>"
    )


def make_fodp() -> str:
    pages = []
    for i, slide in enumerate(SLIDES, start=1):
        title = frame_text(1.2, 1.0, 24.0, 2.0, p(slide["title"], size=30, bold=True, color="#0f766e"))
        subtitle = ""
        if slide.get("subtitle"):
            subtitle = frame_text(1.2, 3.0, 18.0, 1.4, p(slide["subtitle"], size=18, color="#57666f"))

        bullet_items = "".join(bullet(item) for item in slide["bullets"])
        if slide.get("image"):
            text_w = 15.5
            image = image_frame(18.0, 3.0, 9.0, 10.5, f"../assets/{slide['image']}")
        else:
            text_w = 25.0
            image = ""
        body = frame_text(1.4, 4.0, text_w, 11.5, bullet_items)
        footer = frame_text(24.8, 18.1, 2.0, 0.8, p(str(i), size=14, color="#57666f"))
        page = (
            f"<draw:page draw:name=\"page{i}\" draw:style-name=\"dp1\" draw:master-page-name=\"Default\">"
            f"{title}{subtitle}{body}{image}{footer}"
            "</draw:page>"
        )
        pages.append(page)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document
  xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
  xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
  xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"
  xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
  xmlns:xlink="http://www.w3.org/1999/xlink"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0"
  xmlns:number="urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0"
  xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0"
  xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"
  office:version="1.3"
  office:mimetype="application/vnd.oasis.opendocument.presentation">
  <office:meta>
    <dc:title>Norwegian Educational Regulations RAG System</dc:title>
  </office:meta>
  <office:settings/>
  <office:scripts/>
  <office:font-face-decls/>
  <office:styles>
    <style:default-style style:family="graphic">
      <style:graphic-properties draw:fill-color="#fffdf8" draw:stroke="none"/>
      <style:paragraph-properties fo:text-align="start"/>
      <style:text-properties fo:font-family="Liberation Sans"/>
    </style:default-style>
    <style:default-style style:family="paragraph">
      <style:paragraph-properties fo:margin-top="0cm" fo:margin-bottom="0.18cm"/>
      <style:text-properties fo:font-family="Liberation Sans" fo:color="#1e2a2f" fo:font-size="22pt"/>
    </style:default-style>
    <style:default-style style:family="text">
      <style:text-properties fo:font-family="Liberation Sans"/>
    </style:default-style>
    <style:style style:name="dp1" style:family="drawing-page">
      <style:drawing-page-properties draw:fill="solid" draw:fill-color="#f4f1e8"/>
    </style:style>
  </office:styles>
  <office:automatic-styles>
    <style:page-layout style:name="PM1">
      <style:page-layout-properties fo:page-width="28cm" fo:page-height="19cm" style:print-orientation="landscape" presentation:display-header="false" presentation:display-footer="false" presentation:display-page-number="true" presentation:display-date-time="false" draw:fill="solid" draw:fill-color="#f4f1e8"/>
    </style:page-layout>
  </office:automatic-styles>
  <office:master-styles>
    <style:master-page style:name="Default" style:page-layout-name="PM1"/>
  </office:master-styles>
  <office:body>
    <office:presentation>
      {''.join(pages)}
    </office:presentation>
  </office:body>
</office:document>
"""


def make_notes_html() -> str:
    sections = []
    for note in NOTES:
        items = "".join(f"<li>{escape(item)}</li>" for item in note["notes"])
        sections.append(
            f"""
            <section class="slide-note">
              <h2>{escape(note['title'])}</h2>
              <ul>{items}</ul>
            </section>
            """
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Presentation Speaker Notes</title>
  <style>
    body {{
      font-family: Georgia, "Times New Roman", serif;
      margin: 36px 42px;
      color: #1e2a2f;
      line-height: 1.45;
    }}
    h1 {{
      font-size: 24pt;
      margin-bottom: 8px;
    }}
    .intro {{
      color: #57666f;
      margin-bottom: 24px;
      font-size: 12pt;
    }}
    .slide-note {{
      page-break-inside: avoid;
      margin-bottom: 28px;
      padding-bottom: 18px;
      border-bottom: 1px solid #d8d0c1;
    }}
    h2 {{
      font-size: 16pt;
      color: #0f766e;
      margin: 0 0 10px;
    }}
    li {{
      margin-bottom: 8px;
      font-size: 12pt;
    }}
  </style>
</head>
<body>
  <h1>Speaker Notes: Norwegian Educational Regulations RAG System</h1>
  <p class="intro">This document provides concise notes on what to say for each slide during the 10-minute university presentation.</p>
  {''.join(sections)}
</body>
</html>
"""


def main() -> None:
    GENERATED.mkdir(parents=True, exist_ok=True)
    (GENERATED / "university_presentation.fodp").write_text(make_fodp(), encoding="utf-8")
    (GENERATED / "speaker_notes.html").write_text(make_notes_html(), encoding="utf-8")


if __name__ == "__main__":
    main()
