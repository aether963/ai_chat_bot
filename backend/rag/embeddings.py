from langchain_openai import OpenAIEmbeddings


def embed_chunks(chunks):
    embeddings_model = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    texts = [chunk.page_content for chunk in chunks]

    vectors = embeddings_model.embed_documents(texts)

    return vectors
