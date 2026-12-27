from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from rag.vector_store import get_vector_store


def format_docs(documents):
    return "\n\n".join(document.page_content for document in documents)


def get_rag_chain():
    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(
        search_kwargs={"k": 3}
    )

    prompt = ChatPromptTemplate.from_template(
        """
        Answer the question using only the context below.
        If the context does not contain the answer, say you don't know.

        Context:
        {context}

        Question:
        {question}
        """
    )

    llm = ChatOpenAI(model="gpt-4o-mini")

    chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain
