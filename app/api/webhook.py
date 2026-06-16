import logging

from fastapi import APIRouter, BackgroundTasks, Request, Response
from twilio.request_validator import RequestValidator

from app.config import settings
from app.models.contract import SessionState
from app.services.contract_analyzer import analyze_contract
from app.services.pdf_extractor import download_and_extract
from app.services.whatsapp_sender import send_analysis, send_message
from app.session import store

logger = logging.getLogger(__name__)

router = APIRouter()

_validator = RequestValidator(settings.twilio_auth_token)


def _validate_twilio(request: Request, form: dict) -> bool:
    if settings.skip_twilio_validation:
        logger.warning("Twilio signature validation SKIPPED (dev mode)")
        return True
    url = settings.app_base_url.rstrip("/") + "/webhook/whatsapp"
    signature = request.headers.get("X-Twilio-Signature", "")
    valid = _validator.validate(url, form, signature)
    if not valid:
        logger.warning("Signature mismatch — expected URL: %s | signature received: %s", url, signature)
    return valid


async def _handle_message(
    from_number: str,
    body: str,
    num_media: int,
    media_url: str,
    media_content_type: str,
) -> None:
    try:
        if num_media > 0 and "pdf" in media_content_type.lower():
            send_message(from_number, "Analyzing your contract, please wait...")
            try:
                contract_text = await download_and_extract(
                    media_url,
                    settings.twilio_account_sid,
                    settings.twilio_auth_token,
                )
            except ValueError as e:
                send_message(from_number, f"Could not read the PDF: {e}")
                return

            analysis = analyze_contract(contract_text)

            session = store.get(from_number) or SessionState(phone_number=from_number)
            session.contract_text = contract_text
            session.analysis = analysis
            session.vectorstore = None
            session.messages = []
            store.set(from_number, session)

            send_analysis(from_number, analysis)
            send_message(
                from_number,
                "You can now ask follow-up questions about this contract.",
            )

        elif num_media > 0:
            send_message(
                from_number,
                "Please send the contract as a PDF file.",
            )

        else:
            session = store.get(from_number)
            if session is None or session.contract_text is None:
                send_message(
                    from_number,
                    "Send me a contract PDF and I'll analyze it for you.",
                )
                return

            # RAG follow-up — wired up in Phase 4
            from app.services.rag_service import answer_question, build_vectorstore

            if session.vectorstore is None:
                session.vectorstore = build_vectorstore(
                    session.contract_text, from_number.replace("+", "p").replace(":", "_")
                )
                store.set(from_number, session)

            answer = answer_question(body, session.vectorstore, session.messages)
            session.messages.append({"role": "user", "content": body})
            session.messages.append({"role": "assistant", "content": answer})
            store.set(from_number, session)
            send_message(from_number, answer)

    except Exception:
        logger.exception("Error handling message from %s", from_number)
        send_message(from_number, "Something went wrong. Please try again.")


@router.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request, background_tasks: BackgroundTasks):
    form = dict(await request.form())

    logger.info("Webhook received — From: %s | NumMedia: %s | Body: %.60r",
                form.get("From"), form.get("NumMedia"), form.get("Body", ""))

    if not _validate_twilio(request, form):
        logger.warning("Rejected request (403) from %s", request.client.host)
        return Response(status_code=403)

    from_number = form.get("From", "")
    body = form.get("Body", "").strip()
    num_media = int(form.get("NumMedia", 0))
    media_url = form.get("MediaUrl0", "")
    media_content_type = form.get("MediaContentType0", "")

    background_tasks.add_task(
        _handle_message,
        from_number,
        body,
        num_media,
        media_url,
        media_content_type,
    )

    return Response(status_code=200)
