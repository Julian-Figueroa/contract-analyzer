from typing import List

from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.retrieval import create_retrieval_chain
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings

_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)

_embeddings = OpenAIEmbeddings(
    model=settings.embedding_model,
    api_key=settings.openai_api_key,
)

_llm = ChatOpenAI(
    model=settings.llm_model,
    api_key=settings.openai_api_key,
    temperature=0,
)

_QA_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a contract analyst. Answer the question using only the contract excerpts below. "
        "If the contract does not address the question, say so clearly — do not speculate.\n\n"
        "Contract excerpts:\n{context}",
    ),
    ("human", "{input}"),
])


def build_vectorstore(contract_text: str, collection_name: str) -> Chroma:
    chunks = _splitter.split_text(contract_text)
    return Chroma.from_texts(chunks, _embeddings, collection_name=collection_name)


def answer_question(
    question: str,
    vectorstore: Chroma,
    conversation_history: List[dict],
) -> str:
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    combine_chain = create_stuff_documents_chain(_llm, _QA_PROMPT)
    rag_chain = create_retrieval_chain(retriever, combine_chain)
    result = rag_chain.invoke({"input": question})
    return result["answer"]
