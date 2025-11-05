# OpenAPI Chat

A Python-based RAG (Retrieval-Augmented Generation) implementation for chatting with OpenAPI specifications. Users can upload OpenAPI docs and ask natural language questions about endpoints, schemas, and API capabilities through a Streamlit interface.

## Features

- 📝 **OpenAPI 3.x & Swagger 2.0 Support**: Parse and understand various OpenAPI specification formats
- 🔍 **Intelligent Document Processing**: Extract and chunk API documentation for optimal retrieval
- 💬 **RAG-Based Chat Interface**: Ask natural language questions about your APIs
- 🎯 **Schema-Aware Responses**: Understand API endpoints, parameters, and response structures
- ⚡ **Vector Search**: Fast similarity search using FAISS or Chroma
- 🎨 **Streamlit UI**: Clean, interactive web interface

## Quick Start

### 1. Setup Environment

```bash
# Clone the repository
git clone https://github.com/manick02/openapi-chat.git
cd openapi-chat

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
```

### 2. Try the OpenAPI Parser

```bash
# Test with sample cats API
python demo_parser.py

# Or use the parser directly
python -m src.parsers.openapi_parser data/cats-api.yaml
```

### 3. Run Tests

```bash
python tests/test_openapi_parser.py
```

## Project Structure

```
openapi-chat/
├── src/
│   ├── parsers/          # OpenAPI specification parsers
│   ├── rag/              # RAG pipeline components (coming soon)
│   ├── chains/           # LangChain custom chains (coming soon)
│   └── utils/            # Helper functions (coming soon)
├── data/                 # Sample OpenAPI specs for testing
├── tests/                # Unit and integration tests
├── .github/              # GitHub configuration and Copilot instructions
├── pyproject.toml        # Project configuration and dependencies
└── README.md            # This file
```

## OpenAPI Parser Usage

The `OpenAPIParser` class extracts path information from OpenAPI specifications and converts them into searchable documents for RAG processing:

```python
from src.parsers import OpenAPIParser

# Initialize parser
parser = OpenAPIParser()

# Load OpenAPI specification
parser.load_spec("path/to/your/openapi.yaml")

# Get searchable documents for RAG
documents = parser.get_all_searchable_texts()

# Each document contains:
# - content: Formatted text describing API endpoints
# - metadata: Path, operations, tags, etc.

for doc in documents:
    print(f"Path: {doc['metadata']['path']}")
    print(f"Content: {doc['content'][:200]}...")
```

## Example Questions

Once you have the RAG system running, you can ask questions like:

- "How do I create a new cat?"
- "What are the available cat colors?"
- "What's the difference between PUT and PATCH for updating cats?"
- "What HTTP status codes does the API return?"
- "How can I filter cats by age?"

## Development

### Adding Dependencies

```bash
# Add to pyproject.toml, then:
pip install -e .
```

### Running in Development Mode

```bash
# Activate virtual environment
source venv/bin/activate

# Install in editable mode
pip install -e .

# Your changes will be reflected immediately
```

## Coming Soon

- 🚀 **Streamlit Web Interface**: Upload and chat with your OpenAPI specs
- 🧠 **LangChain Integration**: Advanced RAG chains for better responses
- 📊 **Vector Store Integration**: FAISS and Chroma support
- 🎨 **Rich Response Formatting**: Code examples and interactive elements
- 🔒 **API Authentication**: Support for various auth methods

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run existing tests to ensure nothing breaks
6. Submit a pull request

## License

MIT License - see LICENSE file for details.

---

Built with ❤️ using Python, LangChain, and Streamlit.