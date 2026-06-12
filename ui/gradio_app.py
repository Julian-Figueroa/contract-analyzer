from typing import Optional

import gradio as gr

from app.models.contract import RiskLevel
from app.services.contract_analyzer import analyze_contract
from app.services.pdf_extractor import extract_text_from_bytes

_RISK_EMOJI = {
    RiskLevel.LOW: "🟢",
    RiskLevel.MEDIUM: "🟡",
    RiskLevel.HIGH: "🔴",
}


def _format_analysis(analysis) -> str:
    lines = [
        f"## {analysis.contract_type}",
        f"**Overall Risk:** {_RISK_EMOJI[analysis.overall_risk]} {analysis.overall_risk.value.upper()}",
        "",
        "### Summary",
        analysis.summary,
        "",
        "### Key Clauses",
    ]
    for clause in analysis.key_clauses:
        emoji = _RISK_EMOJI[clause.risk_level]
        lines += [
            f"**{clause.clause_type}** {emoji} {clause.risk_level.value.upper()}",
            f"> {clause.excerpt}",
            f"{clause.explanation}",
            "",
        ]
    lines += ["### Recommendations"]
    for i, rec in enumerate(analysis.recommendations, 1):
        lines.append(f"{i}. {rec}")
    return "\n".join(lines)


def run_analysis(file_path: Optional[str]):
    if file_path is None:
        return "Upload a PDF to begin."
    try:
        with open(file_path, "rb") as f:
            pdf_bytes = f.read()
        text = extract_text_from_bytes(pdf_bytes)
        analysis = analyze_contract(text)
        return _format_analysis(analysis)
    except ValueError as e:
        return f"**Error:** {e}"
    except Exception as e:
        return f"**Unexpected error:** {e}"


ui = gr.Blocks(title="Contract Analyzer")
with ui:
    gr.Markdown("# Contract Analyzer\nUpload an NDA or service contract to get a structured risk analysis.")
    with gr.Row():
        file_input = gr.File(label="Contract PDF", file_types=[".pdf"], type="filepath")
    analyze_btn = gr.Button("Analyze", variant="primary")
    output = gr.Markdown(label="Analysis")

    analyze_btn.click(fn=run_analysis, inputs=file_input, outputs=output, api_name=False)

ui.show_api = False
