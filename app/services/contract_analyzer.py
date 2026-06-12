from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import settings
from app.models.contract import ContractAnalysis

_SYSTEM_PROMPT = """\
You are an expert contract lawyer specializing in risk assessment for NDAs, employment agreements, and service contracts.
Analyze the contract text provided and extract key clauses with their associated risk levels.

For each clause, assess risk as:
- low: standard, balanced, or favorable to the recipient
- medium: potentially concerning, requires attention
- high: very one-sided, unusual, or potentially harmful

Be precise: quote actual text from the contract in the excerpt field.
Cover at minimum: compensation, termination, liability, IP ownership, and non-compete/non-solicitation clauses when present.
"""

_HUMAN_PROMPT = """\
Please analyze the following contract:

{contract_text}
"""

_llm = ChatOpenAI(
    model=settings.llm_model,
    api_key=settings.openai_api_key,
    temperature=0,
)

_chain = (
    ChatPromptTemplate.from_messages([
        ("system", _SYSTEM_PROMPT),
        ("human", _HUMAN_PROMPT),
    ])
    | _llm.with_structured_output(ContractAnalysis)
)


def analyze_contract(contract_text: str) -> ContractAnalysis:
    if not contract_text.strip():
        raise ValueError("Contract text is empty — the PDF may be scanned or unreadable.")
    return _chain.invoke({"contract_text": contract_text})
