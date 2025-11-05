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

### 1. Prerequisites

- **Python 3.9 or higher** - Check with `python3 --version`
- **Git** - For cloning the repository
- **Virtual environment** - Recommended for dependency isolation

### 2. Local Environment Setup

```bash
# Clone the repository
git clone https://github.com/manick02/openapi-chat.git
cd openapi-chat

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Verify virtual environment is active (you should see (venv) in your prompt)
which python  # Should point to venv/bin/python

# Upgrade pip (optional but recommended)
pip install --upgrade pip

# Install the project in editable mode with dependencies
pip install -e .

# Verify installation
python -c "from src.parsers import OpenAPIParser; print('✅ Installation successful!')"
```

### 3. Environment Variables (Optional)

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API keys (for future RAG features)
# OPENAI_API_KEY=your_key_here
```

### 4. Try the OpenAPI Parser

```bash
# Run the interactive demo
python demo_parser.py

# Test parser with the sample cats API
python -m src.parsers.openapi_parser data/cats-api.yaml

# Test with your own OpenAPI spec
python -m src.parsers.openapi_parser path/to/your/openapi.yaml
```

### 5. Run Tests

```bash
# Quick test - run basic test suite (no extra dependencies needed)
python tests/test_openapi_parser.py

# Full test suite with pytest (install pytest if needed)
pip install pytest pytest-cov
pytest tests/ -v

# Run tests with coverage report
pytest tests/ --cov=src --cov-report=term-missing

# Using the development script (recommended)
./dev.sh test  # Runs both basic and pytest with coverage
```

**Current Test Coverage:** ~75% (7 test cases covering core functionality)

### 6. Troubleshooting

**Virtual Environment Issues:**
```bash
# If virtual environment activation fails, recreate it
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

**Import Errors:**
```bash
# Make sure you're in the project root directory
pwd  # Should show .../openapi-chat

# Reinstall in editable mode
pip install -e .
```

**Missing Dependencies:**
```bash
# Install all dependencies including development tools
pip install -e ".[dev]"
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

### Quick Development Setup

```bash
# Use the development helper script for easy setup
./dev.sh setup          # Create virtual environment
source venv/bin/activate # Activate environment  
./dev.sh install        # Install all dependencies
./dev.sh test           # Run tests
./dev.sh demo           # Run demo
```

### Development Helper Script

The `./dev.sh` script provides convenient commands for development:

```bash
./dev.sh setup     # Create virtual environment
./dev.sh install   # Install dependencies
./dev.sh test      # Run all tests with coverage
./dev.sh demo      # Run the OpenAPI parser demo
./dev.sh lint      # Check code quality
./dev.sh format    # Format code with black and isort
./dev.sh parse <path>  # Parse custom OpenAPI spec
./dev.sh help      # Show all available commands
```

### Manual Development Setup

```bash
# Clone and setup (as above)
git clone https://github.com/manick02/openapi-chat.git
cd openapi-chat
python3 -m venv venv
source venv/bin/activate

# Install with development dependencies
pip install -e ".[dev]"

# Install additional testing tools
pip install pytest-cov black isort flake8
```

### Running Tests

```bash
# Basic test runner (no additional dependencies)
python tests/test_openapi_parser.py

# With pytest (more detailed output)
pytest tests/ -v

# With coverage reporting
pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

# Run specific test methods
pytest tests/test_openapi_parser.py::TestOpenAPIParser::test_load_spec_success -v

# Watch mode for continuous testing during development
pip install pytest-watch
ptw tests/
```

### Code Quality

```bash
# Format code with black
black src/ tests/

# Sort imports with isort
isort src/ tests/

# Lint with flake8
flake8 src/ tests/

# Type checking with mypy
mypy src/

# Run all quality checks
black src/ tests/ && isort src/ tests/ && flake8 src/ tests/ && mypy src/
```

### Adding Dependencies

```bash
# Edit pyproject.toml to add new dependencies
# For runtime dependencies, add to [project.dependencies]
# For development dependencies, add to [project.optional-dependencies.dev]

# Then reinstall
pip install -e ".[dev]"
```

### Testing with Different OpenAPI Specs

```bash
# Test with various OpenAPI specifications
python -m src.parsers.openapi_parser your-api.yaml
python -m src.parsers.openapi_parser your-api.json

# Test error handling
python -m src.parsers.openapi_parser nonexistent.yaml  # Should show error
```

## Current Status

### ✅ Completed Features

- **OpenAPI Parser** - Comprehensive parsing of OpenAPI 3.x and Swagger 2.0 specifications
- **Document Extraction** - Convert API documentation to searchable text for RAG processing  
- **Test Suite** - 75% test coverage with both basic and pytest implementations
- **Sample API** - Complete cats management API for testing and development
- **Development Tools** - Helper scripts for setup, testing, and development workflow
- **Project Structure** - Modern Python project with pyproject.toml and virtual environment

### 🚧 In Progress

- **RAG Pipeline** - LangChain integration for document processing and retrieval
- **Vector Storage** - FAISS/Chroma implementation for embedding storage
- **Streamlit Interface** - Web UI for uploading specs and chatting

### 📋 Next Steps

1. **Create RAG Pipeline** - Implement LangChain document loaders and text splitters
2. **Add Vector Storage** - Integrate FAISS for fast similarity search
3. **Build Chat Interface** - Streamlit app with file upload and conversation UI
4. **Add LLM Integration** - OpenAI/Anthropic integration for generating responses
5. **Enhance Parser** - Support for more OpenAPI features and error handling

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