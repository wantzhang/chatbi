from typing import Dict, List, Optional, Tuple
from langchain.prompts import ChatPromptTemplate
from langchain.schema import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.output_parsers import PydanticOutputParser
from .hyde import hyde_generate
from ..schemas.chat import BIIntent


def build_rag_chain(llm, retriever, system_prompt: Optional[str] = None):
    template = (
        "{context}\n\n"
        "User: {question}\n"
        "Assistant:"
    )
    if system_prompt:
        template = system_prompt + "\n" + template
    prompt = ChatPromptTemplate.from_template(template)
    parser = StrOutputParser()

    def runnable(inputs: Dict[str, str]) -> str:
        question = inputs["question"]
        docs: List[Document] = inputs.get("docs", [])
        context = "\n".join([d.page_content for d in docs])
        msg = prompt.format_messages(context=context, question=question)
        out = llm.invoke(msg)
        return parser.parse(out.content)

    def retrieve(question: str, hyde: bool = False) -> List[Document]:
        q = hyde_generate(llm, question) if hyde else question
        return retriever.get_relevant_documents(q)

    return runnable, retrieve


def build_structured_chain(llm, system_prompt: Optional[str] = None):
    parser = PydanticOutputParser(pydantic_object=BIIntent)
    template = (
        "{prefix}\n"
        "User: {question}\n"
        "Assistant: {format_instructions}"
    )
    prefix = system_prompt or "Parse the BI intent into JSON fields."
    prompt = ChatPromptTemplate.from_template(template)

    def runnable(question: str) -> BIIntent:
        tries = 2
        last_err = None
        for _ in range(tries + 1):
            msgs = prompt.format_messages(
                prefix=prefix, question=question, format_instructions=parser.get_format_instructions()
            )
            out = llm.invoke(msgs)
            try:
                return parser.parse(out.content)
            except Exception as e:
                last_err = e
                # minimal repair hint
                question = question + "\nPlease output valid JSON for the schema."
        raise last_err

    return runnable
