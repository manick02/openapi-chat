#!/bin/bash
# Development helper script for OpenAPI Chat

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if virtual environment is activated
check_venv() {
    if [[ "$VIRTUAL_ENV" == "" ]]; then
        print_error "Virtual environment not activated. Run 'source venv/bin/activate' first."
        exit 1
    fi
    print_success "Virtual environment activated: $VIRTUAL_ENV"
}

# Setup development environment
setup() {
    print_header "Setting up development environment"
    
    if [[ ! -d "venv" ]]; then
        print_warning "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    print_warning "Activate virtual environment with: source venv/bin/activate"
    print_warning "Then run: ./dev.sh install"
}

# Install dependencies
install() {
    check_venv
    print_header "Installing dependencies"
    
    pip install --upgrade pip
    pip install -e ".[dev]"
    pip install pytest-cov
    
    print_success "Dependencies installed"
}

# Run tests
test() {
    check_venv
    print_header "Running tests"
    
    # Basic test
    echo "Running basic tests..."
    python tests/test_openapi_parser.py
    
    # Pytest with coverage
    echo -e "\nRunning pytest with coverage..."
    pytest tests/ --cov=src --cov-report=term-missing
    
    print_success "All tests passed"
}

# Run demo
demo() {
    check_venv
    print_header "Running demo"
    
    python demo_parser.py
    
    print_success "Demo completed"
}

# Lint and format code
lint() {
    check_venv
    print_header "Code quality checks"
    
    # Check if tools are installed
    if ! command -v black &> /dev/null; then
        print_warning "Installing code quality tools..."
        pip install black isort flake8
    fi
    
    echo "Formatting with black..."
    black src/ tests/ --check --diff || (print_warning "Code needs formatting. Run: black src/ tests/")
    
    echo "Checking import order with isort..."
    isort src/ tests/ --check-only --diff || (print_warning "Imports need sorting. Run: isort src/ tests/")
    
    echo "Linting with flake8..."
    flake8 src/ tests/ || (print_warning "Linting issues found")
    
    print_success "Code quality checks completed"
}

# Format code
format() {
    check_venv
    print_header "Formatting code"
    
    # Install tools if needed
    if ! command -v black &> /dev/null; then
        print_warning "Installing code quality tools..."
        pip install black isort flake8
    fi
    
    echo "Formatting with black..."
    black src/ tests/
    
    echo "Sorting imports with isort..."
    isort src/ tests/
    
    print_success "Code formatted"
}

# Parse a custom OpenAPI spec or directory of specs
parse() {
    check_venv
    if [[ $# -eq 0 ]]; then
        print_error "Usage: ./dev.sh parse <path-to-openapi-spec-or-directory>"
        print_warning "Examples:"
        print_warning "  ./dev.sh parse data/cats-api.yaml        # Single API spec"
        print_warning "  ./dev.sh parse data/                     # Directory with multiple specs"
        exit 1
    fi
    
    if [[ -d "$1" ]]; then
        print_header "Parsing multiple OpenAPI specifications from directory: $1"
    else
        print_header "Parsing OpenAPI specification: $1"
    fi
    python -m src.parsers.openapi_parser "$1"
}

# Show help
help() {
    echo "OpenAPI Chat Development Helper"
    echo ""
    echo "Usage: ./dev.sh <command>"
    echo ""
    echo "Commands:"
    echo "  setup     - Create virtual environment"
    echo "  install   - Install dependencies"
    echo "  test      - Run all tests"
    echo "  demo      - Run the demo script"
    echo "  lint      - Check code quality"
    echo "  format    - Format code"
    echo "  parse     - Parse OpenAPI spec(s) - supports files and directories"
    echo "  help      - Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./dev.sh setup"
    echo "  source venv/bin/activate"
    echo "  ./dev.sh install"
    echo "  ./dev.sh test"
    echo "  ./dev.sh parse data/cats-api.yaml        # Parse single API"
    echo "  ./dev.sh parse data/                     # Parse all APIs in directory"
}

# Main command dispatcher
case "$1" in
    setup)
        setup
        ;;
    install)
        install
        ;;
    test)
        test
        ;;
    demo)
        demo
        ;;
    lint)
        lint
        ;;
    format)
        format
        ;;
    parse)
        shift
        parse "$@"
        ;;
    help|--help|-h|"")
        help
        ;;
    *)
        print_error "Unknown command: $1"
        help
        exit 1
        ;;
esac