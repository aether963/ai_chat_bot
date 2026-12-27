
from typing import TypedDict, Annotated

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    BaseMessage,
    AIMessage
)
from rag.vector_store import get_vector_store
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

# Retrieve relevant chunks from the vector store
vector_store = get_vector_store()

retriever = vector_store.as_retriever(
    search_kwargs={"k": 3}
)


# 1. Define the graph state

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# 2. Initialize the LLM

model = ChatOpenAI(
    model="gpt-4o-mini",
    streaming=True,
    temperature=0.7,
)

model2 = ChatOpenAI(
    model="gpt-4o-mini",
    streaming=False,
    temperature=0,
).with_config({"tags": ["query_rewrite"]})

# rewriting the query


def rewrite_query(messages):
    prompt = [
        SystemMessage(
            content=(
                "You are a query rewriting assistant. "
                "Rewrite the latest user question into a standalone "
                "question using the conversation history. "
                "Resolve references such as 'it', 'they', and 'them'. "
                "Do not answer the question. "
                "Return only the rewritten question. "
                "If the latest question is already standalone, return it unchanged."
            )
        ),
        *messages,
    ]

    response = model2.invoke(prompt)

    return response.content


# 3. Define the chatbot node

def chat_node(state: ChatState):
    messages = state["messages"]

    # Find the latest user message to use as the retrieval query
    latest_user_message = next(
        message
        for message in reversed(messages)
        if isinstance(message, HumanMessage)
    )
    rewritten_query = rewrite_query(messages)

    print("Original query:", latest_user_message.content)
    print("Rewritten query:", rewritten_query)

    documents = retriever.invoke(rewritten_query)

    # Combine retrieved chunks into one context string
    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    # Give the model the retrieved context and conversation history
    rag_instruction = SystemMessage(
        content=(
            "Answer the user's question using the context below. "
            "If the context does not contain the answer, say you don't know.\n\n"
            f"Context:\n{context}"
        )
    )

    response = model.invoke([rag_instruction] + messages)

  #  print("USER QUERY:", latest_user_message.content)
   # print("NUMBER OF DOCUMENTS:", len(documents))

    for doc in documents:
        print("RETRIEVED:", doc.page_content)

    return {
        "messages": [response]
    }


# 4. Build the graph

builder = StateGraph(ChatState)

builder.add_node("chat_node", chat_node)
builder.add_edge(START, "chat_node")
builder.add_edge("chat_node", END)
