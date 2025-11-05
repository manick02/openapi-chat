# Copilot Instructions for OpenAPI Chat

## Project Overview
This is a Python-based RAG (Retrieval-Augmented Generation) implementation for chatting with OpenAPI specifications. Users can upload OpenAPI docs and ask natural language questions about endpoints, schemas, and API capabilities through a Streamlit interface.

## Architecture Principles
- **RAG-Based**: Use vector embeddings to retrieve relevant API documentation chunks
- **LangChain Integration**: Leverage LangChain for document processing, embeddings, and LLM chains
- **Streamlit UI**: Simple, interactive web interface with file upload and chat
- **Schema-Aware**: Parse and understand OpenAPI 3.x and Swagger 2.0 specifications

## Development Conventions

### File Organization
```
/
  app.py              # Main Streamlit application entry point
  /src
    /rag              # RAG pipeline components (embeddings, retrieval, generation)
    /parsers          # OpenAPI/Swagger specification parsers
    /chains           # LangChain custom chains and prompts
    /utils            # Helper functions and utilities
  /data               # Sample OpenAPI specs for testing
  /tests              # Unit and integration tests
  pyproject.toml      # Project configuration and dependencies
  .env                # Environment variables (API keys, etc.)
```

### RAG Implementation Patterns
- Use `langchain.document_loaders` for OpenAPI spec ingestion
- Implement custom text splitters for API endpoint documentation
- Use `FAISS` or `Chroma` for vector storage and similarity search
- Create specialized prompts for API documentation Q&A

### Streamlit Interface Guidelines
- Use `st.file_uploader()` for OpenAPI spec uploads (JSON/YAML)
- Implement `st.chat_message()` and `st.chat_input()` for conversation flow
- Use `st.session_state` to maintain chat history and loaded specifications
- Display API schemas and examples using `st.code()` or `st.json()`

### OpenAPI Processing
- Parse specs with `pyyaml` and `json` for format flexibility
- Extract endpoints, schemas, parameters, and responses systematically
- Create searchable text chunks from API documentation
- Validate OpenAPI specifications before processing

### LangChain Integration
- Use `OpenAI` or `Anthropic` LLMs with streaming for real-time responses
- Implement retrieval chains with custom prompts for API questions
- Use `ConversationBufferMemory` for maintaining chat context
- Create custom document transformers for OpenAPI content

## Key Dependencies
- **Core**: `streamlit`, `langchain`, `python-dotenv`
- **LLM**: `openai` or `anthropic` for chat completions
- **Vector Store**: `faiss-cpu` or `chromadb` for embeddings storage
- **Parsing**: `pyyaml`, `requests` for OpenAPI spec handling
- **Embeddings**: `sentence-transformers` or OpenAI embeddings

## Development Workflow
1. **Virtual Environment**: Activate with `source venv/bin/activate` (create with `python3 -m venv venv` if needed)
2. **Start Streamlit**: `streamlit run app.py` for local development
3. **Environment Setup**: Configure `.env` with API keys (OPENAI_API_KEY, etc.)
4. **Dependency Management**: Use `pip install -e .` to install project in editable mode
5. **Test with Sample APIs**: Use real OpenAPI specs from popular APIs for testing
6. **Iterative Prompting**: Refine RAG prompts based on API documentation quality

## Common Patterns

### RAG Pipeline
```python
# Document loading and chunking
loader = TextLoader("openapi_spec.yaml")
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000)
docs = text_splitter.split_documents(loader.load())

# Vector store creation
embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_documents(docs, embeddings)

# Retrieval chain
qa_chain = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(streaming=True),
    retriever=vectorstore.as_retriever()
)
```

### Streamlit Session Management
```python
# Initialize session state for chat and uploaded specs
if "messages" not in st.session_state:
    st.session_state.messages = []
if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None
```

### API Documentation Processing
- Extract endpoint descriptions, parameters, and response schemas
- Create contextual chunks that include related schema definitions
- Maintain relationships between endpoints and their data models
- Generate examples from OpenAPI spec for better LLM understanding

## Error Handling
- Validate OpenAPI specs before processing with helpful error messages
- Handle LLM API failures gracefully with fallback responses
- Catch YAML/JSON parsing errors during file upload
- Provide clear feedback when vector store operations fail

## Performance Considerations
- Cache vector stores in session state to avoid re-embedding
- Use streaming responses for better perceived performance
- Implement chunking strategies optimized for API documentation
- Consider using smaller embedding models for faster processing

## Testing Strategy
- Unit tests for OpenAPI parsing and chunking logic
- Integration tests for RAG pipeline with sample specifications
- Streamlit app testing with `streamlit.testing` framework
- Test with various OpenAPI spec formats and sizes

---
*This file will be updated as the project evolves. Keep instructions specific to implemented features.*