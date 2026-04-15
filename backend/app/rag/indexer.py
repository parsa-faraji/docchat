# this is the heart of the RAG system, it is responsible for indexing the documents and creating the vector store
import chromadb
from llama_index.core import VectorStoreIndex, Document, StorageContext
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.chroma import ChromaVectorStore


# initialize chromadb client
chroma_client = chromadb.PersistentClient(path="./chroma_db")
chroma_collection = chroma_client.get_or_create_collection("documents")

# Create the vector store and storage context
vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

def index_document(text: str, doc_id: str):
    # Create a document object
    document = Document(text=text, metadata={"doc_id": doc_id})
    
    # Chunk the text
    parser = SentenceSplitter()
    nodes = parser.get_nodes_from_documents([document])

    #  Build the index
    index = VectorStoreIndex(nodes, storage_context=storage_context)

    return {"doc_id": doc_id, "chunks": len(nodes)}


def query_documents(question: str):
    """Load index from ChromaDB, retrieve relevant chunks, and return them."""

    index = VectorStoreIndex.from_vector_store(vector_store)

    # Create a query engine - this handles retrieval + LLM synthesis
    query_engine = index.as_query_engine(similarity_top_k=3)

    # Run the query
    response = query_engine.query(question)

    return {
        "answer": str(response),
        "sources": [
            {"text": node.text, "score": score}
            for node, score in zip(
                response.source_nodes,
                [n.score for n in response.source_nodes]
            )
        ]
    }