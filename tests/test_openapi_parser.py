"""Tests for OpenAPI parser functionality."""

import pytest
import sys
from pathlib import Path

# Add the src directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from parsers import OpenAPIParser, parse_openapi_spec, get_specs_summary


class TestOpenAPIParser:
    """Test cases for OpenAPIParser class."""
    
    @pytest.fixture
    def sample_spec_path(self):
        """Path to the sample cats API specification."""
        return Path(__file__).parent.parent / "data" / "cats-api.yaml"
    
    @pytest.fixture
    def parser(self):
        """OpenAPIParser instance."""
        return OpenAPIParser()
    
    def test_load_spec_success(self, parser, sample_spec_path):
        """Test successful loading of OpenAPI specification."""
        spec = parser.load_spec(sample_spec_path)
        
        assert spec is not None
        assert isinstance(spec, dict)
        assert 'openapi' in spec
        assert spec['openapi'] == '3.0.3'
        assert parser.openapi_version == '3.0.3'
    
    def test_load_spec_file_not_found(self, parser):
        """Test error handling for missing file."""
        with pytest.raises(FileNotFoundError):
            parser.load_spec("nonexistent.yaml")
    
    def test_get_paths_info(self, parser, sample_spec_path):
        """Test extraction of path information."""
        parser.load_spec(sample_spec_path)
        paths_info = parser.get_paths_info()
        
        assert len(paths_info) == 3
        
        # Check first path (/cats)
        cats_path = paths_info[0]
        assert cats_path['path'] == '/cats'
        assert len(cats_path['operations']) == 2  # GET and POST
        
        # Check operations
        operations = {op['method']: op for op in cats_path['operations']}
        assert 'GET' in operations
        assert 'POST' in operations
        
        get_op = operations['GET']
        assert get_op['summary'] == 'List all cats'
        assert 'Cats' in get_op['tags']
        assert len(get_op['parameters']) > 0
    
    def test_get_searchable_texts(self, parser, sample_spec_path):
        """Test generation of searchable text documents."""
        parser.load_spec(sample_spec_path)
        documents = parser.get_all_searchable_texts()
        
        assert len(documents) == 3
        
        # Check document structure
        for doc in documents:
            assert 'content' in doc
            assert 'metadata' in doc
            assert isinstance(doc['content'], str)
            assert len(doc['content']) > 0
            assert isinstance(doc['metadata'], dict)
            
            # Check metadata structure
            metadata = doc['metadata']
            assert 'path' in metadata
            assert 'operations' in metadata
            assert 'source' in metadata
            assert metadata['source'] == 'openapi_spec'
    
    def test_searchable_text_content(self, parser, sample_spec_path):
        """Test that searchable text contains expected information."""
        parser.load_spec(sample_spec_path)
        documents = parser.get_all_searchable_texts()
        
        cats_doc = next(doc for doc in documents if doc['metadata']['path'] == '/cats')
        content = cats_doc['content']
        
        # Check that content includes key information
        assert 'API Endpoint: /cats' in content
        assert 'GET /cats' in content
        assert 'POST /cats' in content
        assert 'List all cats' in content
        assert 'Add a new cat' in content
        assert 'Parameters:' in content
        assert 'Responses:' in content
    
    def test_convenience_function(self, sample_spec_path):
        """Test the convenience function parse_openapi_spec."""
        documents = parse_openapi_spec(sample_spec_path)
        
        assert len(documents) == 3
        assert all('content' in doc and 'metadata' in doc for doc in documents)
    
    def test_no_spec_loaded_error(self, parser):
        """Test error when trying to get paths without loading spec."""
        with pytest.raises(ValueError, match="No OpenAPI specification loaded"):
            parser.get_paths_info()
        
        with pytest.raises(ValueError, match="No OpenAPI specification loaded"):
            parser.get_all_searchable_texts()


if __name__ == "__main__":
    # Run basic tests if script is executed directly
    import sys
    
    sample_path = Path(__file__).parent.parent / "data" / "cats-api.yaml"
    
    if not sample_path.exists():
        print(f"❌ Sample spec not found at {sample_path}")
        sys.exit(1)
    
    parser = OpenAPIParser()
    
    try:
        # Test loading
        spec = parser.load_spec(sample_path)
        print("✅ Loading spec: PASSED")
        
        # Test paths extraction
        paths = parser.get_paths_info()
        print(f"✅ Extracting paths ({len(paths)} found): PASSED")
        
        # Test document generation
        docs = parser.get_all_searchable_texts()
        print(f"✅ Generating documents ({len(docs)} created): PASSED")
        
        # Test convenience function
        docs2 = parse_openapi_spec(sample_path)
        assert len(docs) == len(docs2)
        print("✅ Convenience function: PASSED")
        
        print("\n🎉 All basic tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)