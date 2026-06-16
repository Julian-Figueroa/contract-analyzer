from typing import List

from twilio.rest import Client

from app.config import settings
from app.models.contract import ContractAnalysis, RiskLevel

_RISK_LABEL = {
    RiskLevel.LOW: "🟢 LOW",
    RiskLevel.MEDIUM: "🟡 MEDIUM",
    RiskLevel.HIGH: "🔴 HIGH",
}

_MAX_LENGTH = 1600

_client = Client(settings.twilio_account_sid, settings.twilio_auth_token)


def _format_analysis(analysis: ContractAnalysis) -> str:
    lines = [
        f"*{analysis.contract_type}*",
        f"Overall Risk: {_RISK_LABEL[analysis.overall_risk]}",
        "",
        "*Summary*",
        analysis.summary,
        "",
        "*Key Clauses*",
    ]
    for clause in analysis.key_clauses:
        lines += [
            f"• *{clause.clause_type}* — {_RISK_LABEL[clause.risk_level]}",
            f'  "{clause.excerpt}"',
            f"  {clause.explanation}",
            "",
        ]
    lines += ["*Recommendations*"]
    for i, rec in enumerate(analysis.recommendations, 1):
        lines.append(f"{i}. {rec}")
    return "\n".join(lines)


def _split(text: str) -> List[str]:
    if len(text) <= _MAX_LENGTH:
        return [text]
    chunks = []
    while text:
        if len(text) <= _MAX_LENGTH:
            chunks.append(text)
            break
        split_at = text.rfind("\n", 0, _MAX_LENGTH)
        if split_at == -1:
            split_at = _MAX_LENGTH
        chunks.append(text[:split_at].strip())
        text = text[split_at:].strip()
    return chunks


def send_message(to: str, body: str) -> None:
    for chunk in _split(body):
        kwargs = {"to": to, "body": chunk}
        if settings.twilio_messaging_service_sid:
            kwargs["messaging_service_sid"] = settings.twilio_messaging_service_sid
        else:
            kwargs["from_"] = settings.twilio_whatsapp_from
        _client.messages.create(**kwargs)


def send_analysis(to: str, analysis: ContractAnalysis) -> None:
    send_message(to, _format_analysis(analysis))
