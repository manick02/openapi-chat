"""Comprehensive tests for OpenAPI parser functionality including directory support."""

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
    def sample_data_dir(self):
        """Path to the data directory containing multiple specs."""
        return Path(__file__).parent.parent / "data"
    
    @pytest.fixture
    def parser(self):
        """OpenAPIParser instance."""
        return OpenAPIParser()
    
    def test_load_spec_success(self, parser, sample_spec_path):
        """Test successful loading of OpenAPI specification."""
        specs = parser.load_spec(sample_spec_path)
        
        assert specs is not None
        assert isinstance(specs, list)
        assert len(specs) == 1
        assert isinstance(specs[0], dict)
        assert 'openapi' in specs[0]
        assert specs[0]['openapi'] == '3.0.3'
    
    def test_load_directory_success(self, parser, sample_data_dir):
        """Test successful loading of multiple OpenAPI specs from directory."""
        specs = parser.load_spec(sample_data_dir)
        
        assert len(specs) >= 3  # Should have at least cats, users, and products APIs
        assert all(isinstance(spec, dict) for spec in specs)
        
        # Check loaded specs info
        specs_info = parser.get_loaded_specs_info()
        assert len(specs_info) == len(specs)
        
        # Verify we have the expected APIs
        api_titles = [info['title'] for info in specs_info]
        assert 'Cats Management API' in api_titles
        assert 'Users Management API' in api_titles
        assert 'Products Inventory API' in api_titles
    
    def test_load_spec_file_not_found(self, parser):
        """Test error handling for missing file."""
        with pytest.raises(FileNotFoundError):
            parser.load_spec("nonexistent.yaml")
    
    def test_load_directory_not_found(self, parser):
        """Test error handling for missing directory."""
        with pytest.raises(FileNotFoundError):
            parser.load_spec("nonexistent_directory")
    
    def test_get_paths_info_single_spec(self, parser, sample_spec_path):
        """Test extraction of path information from single spec."""
        parser.load_spec(sample_spec_path)
        paths_info = parser.get_paths_info()
        
        assert len(paths_info) == 3
        
        # Check first path (/cats)
        cats_path = paths_info[0]
        assert cats_path['path'] == '/cats'
        assert cats_path['source_api'] == 'Cats Management API'
        assert len(cats_path['operations']) == 2  # GET and POST
        
        # Check operations
        operations = {op['method']: op for op in cats_path['operations']}
        assert 'GET' in operations
        assert 'POST' in operations
        
        get_op = operations['GET']
        assert get_op['summary'] == 'List all cats'
        assert 'Cats' in get_op['tags']
        assert len(get_op['parameters']) > 0
    
    def test_get_paths_info_multiple_specs(self, parser, sample_data_dir):
        """Test extraction of path information from multiple specs."""
        parser.load_spec(sample_data_dir)
        paths_info = parser.get_paths_info()
        
        # Should have paths from all APIs
        assert len(paths_info) >= 9  # 3 paths from each of 3 APIs
        
        # Group paths by source API
        paths_by_api = {}
        for path_info in paths_info:
            api_name = path_info['source_api']
            if api_name not in paths_by_api:
                paths_by_api[api_name] = []
            paths_by_api[api_name].append(path_info)
        
        # Check we have paths from all expected APIs
        assert 'Cats Management API' in paths_by_api
        assert 'Users Management API' in paths_by_api
        assert 'Products Inventory API' in paths_by_api
        
        # Verify each API has its expected paths
        assert len(paths_by_api['Cats Management API']) == 3
        assert len(paths_by_api['Users Management API']) == 3
        assert len(paths_by_api['Products Inventory API']) == 3
    
    def test_get_searchable_texts_single_spec(self, parser, sample_spec_path):
        """Test generation of searchable text documents from single spec."""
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
            assert 'source_api' in metadata
            assert metadata['source'] == 'openapi_spec'
            assert metadata['source_api'] == 'Cats Management API'
    
    def test_get_searchable_texts_multiple_specs(self, parser, sample_data_dir):
        """Test generation of searchable text documents from multiple specs."""
        parser.load_spec(sample_data_dir)
        documents = parser.get_all_searchable_texts()
        
        assert len(documents) >= 9
        
        # Group documents by source API
        docs_by_api = {}
        for doc in documents:
            api_name = doc['metadata']['source_api']
            if api_name not in docs_by_api:
                docs_by_api[api_name] = []
            docs_by_api[api_name].append(doc)
        
        # Verify content includes API name
        for doc in documents:
            content = doc['content']
            api_name = doc['metadata']['source_api']
            assert f"API: {api_name}" in content
    
    def test_searchable_text_content_with_source(self, parser, sample_data_dir):
        """Test that searchable text contains source API information."""
        parser.load_spec(sample_data_dir)
        documents = parser.get_all_searchable_texts()
        
        # Find a specific document
        users_doc = next(
            doc for doc in documents 
            if doc['metadata']['path'] == '/users' and doc['metadata']['source_api'] == 'Users Management API'
        )
        content = users_doc['content']
        
        # Check that content includes key information
        assert 'API: Users Management API' in content
        assert 'API Endpoint: /users' in content
        assert 'GET /users' in content
        assert 'POST /users' in content
        assert 'List all users' in content
        assert 'Create a new user' in content
    
    def test_convenience_function_single_file(self, sample_spec_path):
        """Test the convenience function with single file."""
        documents = parse_openapi_spec(sample_spec_path)
        
        assert len(documents) == 3
        assert all('content' in doc and 'metadata' in doc for doc in documents)
    
    def test_convenience_function_directory(self, sample_data_dir):
        """Test the convenience function with directory."""
        documents = parse_openapi_spec(sample_data_dir)
        
        assert len(documents) >= 9
        assert all('content' in doc and 'metadata' in doc for doc in documents)
    
    def test_get_specs_summary_function(self, sample_data_dir):
        """Test the specs summary function."""
        summary = get_specs_summary(sample_data_dir)
        
        assert 'total_specs' in summary
        assert 'total_paths' in summary
        assert 'specs' in summary
        assert 'api_path_counts' in summary
        
        assert summary['total_specs'] >= 3
        assert summary['total_paths'] >= 9
        assert len(summary['specs']) == summary['total_specs']
        
        # Check API path counts
        api_counts = summary['api_path_counts']
        assert 'Cats Management API' in api_counts
        assert 'Users Management API' in api_counts
        assert 'Products Inventory API' in api_counts
        assert api_counts['Cats Management API'] == 3
        assert api_counts['Users Management API'] == 3
        assert api_counts['Products Inventory API'] == 3
    
    def test_no_specs_loaded_error(self, parser):
        """Test error when trying to get paths without loading specs."""
        with pytest.raises(ValueError, match="No OpenAPI specifications loaded"):
            parser.get_paths_info()
        
        with pytest.raises(ValueError, match="No OpenAPI specifications loaded"):
            parser.get_all_searchable_texts()
    
    def test_backward_compatibility(self, parser, sample_spec_path):
        """Test that single-file operations still work as before."""
        # Load single spec (should return list with one item)
        specs = parser.load_spec(sample_spec_path)
        assert len(specs) == 1
        
        # All existing functionality should work
        paths_info = parser.get_paths_info()
        assert len(paths_info) == 3
        
        docs = parser.get_all_searchable_texts()
        assert len(docs) == 3
        
        # Each document should have source_api metadata
        for doc in docs:
            assert 'source_api' in doc['metadata']
            assert doc['metadata']['source_api'] == 'Cats Management API'
    
    def test_file_discovery_filters(self, parser, sample_data_dir):
        """Test that file discovery only picks up OpenAPI files."""
        specs = parser.load_spec(sample_data_dir)
        
        # Should only find OpenAPI/Swagger files, not other files
        specs_info = parser.get_loaded_specs_info()
        filenames = [info['file_name'] for info in specs_info]
        
        # Check that we got the expected files
        expected_files = ['cats-api.yaml', 'users-api.yaml', 'products-api.json']
        for expected in expected_files:
            assert any(expected in filename for filename in filenames)
    
    def test_mixed_formats_support(self, parser, sample_data_dir):
        """Test that both YAML and JSON OpenAPI specs are supported."""
        parser.load_spec(sample_data_dir)
        specs_info = parser.get_loaded_specs_info()
        
        # Should have both .yaml and .json files
        filenames = [info['file_name'] for info in specs_info]
        has_yaml = any(f.endswith('.yaml') or f.endswith('.yml') for f in filenames)
        has_json = any(f.endswith('.json') for f in filenames)
        
        assert has_yaml, "Should support YAML files"
        assert has_json, "Should support JSON files"


if __name__ == "__main__":
    # Run comprehensive tests if script is executed directly
    print("Running comprehensive OpenAPI parser tests...")
    
    data_dir = Path(__file__).parent.parent / "data"
    
    if not data_dir.exists():
        print(f"❌ Data directory not found at {data_dir}")
        sys.exit(1)
    
    # Test directory parsing
    try:
        parser = OpenAPIParser()
        
        # Test loading directory
        specs = parser.load_spec(data_dir)
        print(f"✅ Loading directory ({len(specs)} specs): PASSED")
        
        # Test multi-spec paths extraction
        paths = parser.get_paths_info()
        print(f"✅ Extracting paths from multiple specs ({len(paths)} total): PASSED")
        
        # Test multi-spec document generation
        docs = parser.get_all_searchable_texts()
        print(f"✅ Generating documents from multiple specs ({len(docs)} created): PASSED")
        
        # Test convenience functions
        docs2 = parse_openapi_spec(data_dir)
        assert len(docs) == len(docs2)
        print("✅ Convenience function with directory: PASSED")
        
        # Test summary function
        summary = get_specs_summary(data_dir)
        print(f"✅ Specs summary ({summary['total_specs']} specs, {summary['total_paths']} paths): PASSED")
        
        print(f"\n🎉 All comprehensive tests passed!")
        print(f"📊 Summary: {summary['total_specs']} APIs, {summary['total_paths']} endpoints, {len(docs)} documents")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)