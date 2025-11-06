"""
OpenAPI specification parser for extracting path information.

This module provides functionality to parse OpenAPI 3.x and Swagger 2.0 specifications
and extract path objects that can be used for creating embeddings and storing in vector stores.
Supports both single files and directories containing multiple OpenAPI specifications.
"""

import yaml
import json
import os
import glob
from typing import Dict, List, Any, Optional, Union, Tuple
from pathlib import Path


class OpenAPIParser:
    """Parser for OpenAPI specifications to extract path information for RAG processing."""
    
    def __init__(self):
        self.specs: List[Dict[str, Any]] = []  # Changed to support multiple specs
        self.spec_metadata: List[Dict[str, str]] = []  # Track metadata for each spec
    
    def _is_openapi_file(self, file_path: Path) -> bool:
        """
        Check if a file is likely an OpenAPI specification based on extension and content.
        
        Args:
            file_path: Path to the file to check
            
        Returns:
            True if the file appears to be an OpenAPI spec
        """
        # Check file extension
        if file_path.suffix.lower() not in ['.yaml', '.yml', '.json']:
            return False
        
        # Check if filename suggests OpenAPI spec
        filename_lower = file_path.name.lower()
        openapi_indicators = [
            'openapi', 'swagger', 'api', 'spec', 'schema'
        ]
        
        # If filename contains OpenAPI indicators, it's likely a spec
        if any(indicator in filename_lower for indicator in openapi_indicators):
            return True
        
        # For other files, do a quick content check
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read(1000)  # Read first 1000 characters
                content_lower = content.lower()
                # Look for OpenAPI/Swagger indicators in content
                return any(indicator in content_lower for indicator in ['openapi', 'swagger', 'paths:'])
        except Exception:
            return False
    
    def _discover_openapi_files(self, directory: Path) -> List[Path]:
        """
        Discover OpenAPI specification files in a directory.
        
        Args:
            directory: Directory to search for OpenAPI files
            
        Returns:
            List of paths to potential OpenAPI specification files
        """
        openapi_files = []
        
        # Common OpenAPI file patterns
        patterns = [
            '*.yaml', '*.yml', '*.json',
            '**/openapi.*', '**/swagger.*', 
            '**/api.*', '**/*api*.yaml', '**/*api*.yml', '**/*api*.json'
        ]
        
        for pattern in patterns:
            for file_path in directory.glob(pattern):
                if file_path.is_file() and self._is_openapi_file(file_path):
                    openapi_files.append(file_path)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_files = []
        for file_path in openapi_files:
            if file_path not in seen:
                seen.add(file_path)
                unique_files.append(file_path)
        
        return unique_files
    
    def _load_single_spec(self, file_path: Path) -> Tuple[Dict[str, Any], Dict[str, str]]:
        """
        Load a single OpenAPI specification from a file.
        
        Args:
            file_path: Path to the OpenAPI specification file
            
        Returns:
            Tuple of (spec_dict, metadata_dict)
            
        Raises:
            ValueError: If the file format is not supported or invalid
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() in ['.yaml', '.yml']:
                    spec = yaml.safe_load(f)
                elif file_path.suffix.lower() == '.json':
                    spec = json.load(f)
                else:
                    # Try to parse as YAML first, then JSON
                    content = f.read()
                    try:
                        spec = yaml.safe_load(content)
                    except yaml.YAMLError:
                        spec = json.loads(content)
                        
        except (yaml.YAMLError, json.JSONDecodeError) as e:
            raise ValueError(f"Invalid OpenAPI specification format in {file_path}: {e}")
        
        # Validate basic structure
        if not isinstance(spec, dict):
            raise ValueError(f"OpenAPI specification in {file_path} must be a dictionary")
        
        # Determine OpenAPI version
        openapi_version = None
        if 'openapi' in spec:
            openapi_version = spec['openapi']
        elif 'swagger' in spec:
            openapi_version = spec['swagger']
        else:
            raise ValueError(f"Invalid OpenAPI specification in {file_path}: missing 'openapi' or 'swagger' field")
        
        # Create metadata
        metadata = {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'openapi_version': openapi_version,
            'title': spec.get('info', {}).get('title', 'Unknown API'),
            'version': spec.get('info', {}).get('version', 'Unknown')
        }
        
        return spec, metadata
    
    def load_spec(self, path: Union[str, Path]) -> List[Dict[str, Any]]:
        """
        Load OpenAPI specification(s) from a file or directory.
        
        Args:
            path: Path to an OpenAPI specification file or directory containing specs
            
        Returns:
            List of loaded OpenAPI specifications
            
        Raises:
            FileNotFoundError: If the path doesn't exist
            ValueError: If no valid OpenAPI specs are found or if file format is invalid
        """
        path = Path(path)
        
        if not path.exists():
            raise FileNotFoundError(f"Path not found: {path}")
        
        # Clear previous specs
        self.specs = []
        self.spec_metadata = []
        
        if path.is_file():
            # Single file mode
            spec, metadata = self._load_single_spec(path)
            self.specs.append(spec)
            self.spec_metadata.append(metadata)
        
        elif path.is_dir():
            # Directory mode - discover and load all OpenAPI specs
            openapi_files = self._discover_openapi_files(path)
            
            if not openapi_files:
                raise ValueError(f"No OpenAPI specification files found in directory: {path}")
            
            successful_loads = 0
            errors = []
            
            for file_path in openapi_files:
                try:
                    spec, metadata = self._load_single_spec(file_path)
                    self.specs.append(spec)
                    self.spec_metadata.append(metadata)
                    successful_loads += 1
                except Exception as e:
                    errors.append(f"{file_path}: {e}")
            
            if successful_loads == 0:
                error_msg = f"No valid OpenAPI specifications found in {path}. Errors:\n" + "\n".join(errors)
                raise ValueError(error_msg)
            
            if errors:
                print(f"Warning: {len(errors)} files failed to load:")
                for error in errors:
                    print(f"  - {error}")
        
        else:
            raise ValueError(f"Path must be a file or directory: {path}")
        
        return self.specs
    
    def get_loaded_specs_info(self) -> List[Dict[str, str]]:
        """
        Get information about loaded specifications.
        
        Returns:
            List of metadata for each loaded specification
        """
        return self.spec_metadata.copy()
    
    def get_paths_info(self) -> List[Dict[str, Any]]:
        """
        Extract all path information from all loaded OpenAPI specifications.
        
        Returns:
            List of dictionaries containing path information suitable for embedding
            
        Raises:
            ValueError: If no specifications are loaded
        """
        if not self.specs:
            raise ValueError("No OpenAPI specifications loaded. Call load_spec() first.")
        
        all_paths_info = []
        
        for spec_index, spec in enumerate(self.specs):
            spec_metadata = self.spec_metadata[spec_index]
            paths = spec.get('paths', {})
            
            for path, path_item in paths.items():
                # Extract path-level information
                path_info = {
                    'path': path,
                    'full_path': path,
                    'path_summary': path_item.get('summary', ''),
                    'path_description': path_item.get('description', ''),
                    'operations': [],
                    # Add source information for multi-spec support
                    'source_file': spec_metadata['file_path'],
                    'source_api': spec_metadata['title'],
                    'source_version': spec_metadata['version'],
                    'openapi_version': spec_metadata['openapi_version']
                }
                
                # Extract operation information for each HTTP method
                http_methods = ['get', 'post', 'put', 'patch', 'delete', 'head', 'options', 'trace']
                
                for method in http_methods:
                    if method in path_item:
                        operation = path_item[method]
                        operation_info = self._extract_operation_info(path, method, operation, spec_metadata)
                        path_info['operations'].append(operation_info)
                
                # Add path info even if no operations (for documentation purposes)
                all_paths_info.append(path_info)
        
        return all_paths_info
    
    def _extract_operation_info(self, path: str, method: str, operation: Dict[str, Any], spec_metadata: Dict[str, str]) -> Dict[str, Any]:
        """
        Extract detailed information from an operation.
        
        Args:
            path: The API path
            method: HTTP method
            operation: Operation dictionary from OpenAPI spec
            spec_metadata: Metadata about the source specification
            
        Returns:
            Dictionary containing operation information
        """
        operation_info = {
            'path': path,
            'method': method.upper(),
            'operation_id': operation.get('operationId', f"{method}_{path.replace('/', '_').replace('{', '').replace('}', '')}"),
            'summary': operation.get('summary', ''),
            'description': operation.get('description', ''),
            'tags': operation.get('tags', []),
            'parameters': [],
            'request_body': None,
            'responses': {},
            'security': operation.get('security', [])
        }
        
        # Extract parameters
        parameters = operation.get('parameters', [])
        for param in parameters:
            param_info = {
                'name': param.get('name', ''),
                'in': param.get('in', ''),
                'description': param.get('description', ''),
                'required': param.get('required', False),
                'schema': param.get('schema', {}),
                'type': self._get_parameter_type(param)
            }
            operation_info['parameters'].append(param_info)
        
        # Extract request body (OpenAPI 3.x)
        if 'requestBody' in operation:
            request_body = operation['requestBody']
            operation_info['request_body'] = {
                'description': request_body.get('description', ''),
                'required': request_body.get('required', False),
                'content_types': list(request_body.get('content', {}).keys()),
                'schema': self._extract_content_schema(request_body.get('content', {}))
            }
        
        # Extract responses
        responses = operation.get('responses', {})
        for status_code, response in responses.items():
            response_info = {
                'status_code': status_code,
                'description': response.get('description', ''),
                'content_types': list(response.get('content', {}).keys()) if 'content' in response else [],
                'schema': self._extract_content_schema(response.get('content', {})) if 'content' in response else None
            }
            operation_info['responses'][status_code] = response_info
        
        return operation_info
    
    def _get_parameter_type(self, param: Dict[str, Any]) -> str:
        """Extract parameter type from parameter definition."""
        if 'schema' in param:
            return param['schema'].get('type', 'unknown')
        elif 'type' in param:  # Swagger 2.0
            return param['type']
        return 'unknown'
    
    def _extract_content_schema(self, content: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract schema from content definition."""
        if not content:
            return None
        
        # Get the first content type's schema
        for content_type, content_info in content.items():
            if 'schema' in content_info:
                return content_info['schema']
        
        return None
    
    def get_searchable_text(self, path_info: Dict[str, Any]) -> str:
        """
        Convert path information into searchable text for embedding.
        
        Args:
            path_info: Dictionary containing path information
            
        Returns:
            Formatted text suitable for embedding and search
        """
        text_parts = []
        
        # Add source information for multi-spec support
        if path_info.get('source_api'):
            text_parts.append(f"API: {path_info['source_api']}")
        
        # Add path information
        text_parts.append(f"API Endpoint: {path_info['path']}")
        
        if path_info.get('path_summary'):
            text_parts.append(f"Path Summary: {path_info['path_summary']}")
        
        if path_info.get('path_description'):
            text_parts.append(f"Path Description: {path_info['path_description']}")
        
        # Add operation information
        for operation in path_info.get('operations', []):
            text_parts.append(f"\n{operation['method']} {path_info['path']}")
            
            if operation.get('summary'):
                text_parts.append(f"Summary: {operation['summary']}")
            
            if operation.get('description'):
                text_parts.append(f"Description: {operation['description']}")
            
            if operation.get('tags'):
                text_parts.append(f"Tags: {', '.join(operation['tags'])}")
            
            # Add parameter information
            if operation.get('parameters'):
                params_text = []
                for param in operation['parameters']:
                    param_desc = f"{param['name']} ({param['in']}, {param['type']})"
                    if param.get('required'):
                        param_desc += " [required]"
                    if param.get('description'):
                        param_desc += f": {param['description']}"
                    params_text.append(param_desc)
                
                text_parts.append(f"Parameters: {'; '.join(params_text)}")
            
            # Add request body information
            if operation.get('request_body'):
                rb = operation['request_body']
                rb_text = f"Request Body: {rb.get('description', 'Request body')}"
                if rb.get('content_types'):
                    rb_text += f" (Content-Type: {', '.join(rb['content_types'])})"
                text_parts.append(rb_text)
            
            # Add response information
            if operation.get('responses'):
                responses_text = []
                for status_code, response in operation['responses'].items():
                    resp_desc = f"{status_code}: {response.get('description', 'Response')}"
                    if response.get('content_types'):
                        resp_desc += f" ({', '.join(response['content_types'])})"
                    responses_text.append(resp_desc)
                
                text_parts.append(f"Responses: {'; '.join(responses_text)}")
        
        return '\n'.join(text_parts)
    
    def get_all_searchable_texts(self) -> List[Dict[str, Any]]:
        """
        Get all path information as searchable text documents from all loaded specifications.
        
        Returns:
            List of dictionaries with 'content' and 'metadata' for each path
        """
        if not self.specs:
            raise ValueError("No OpenAPI specifications loaded. Call load_spec() first.")
        
        paths_info = self.get_paths_info()
        documents = []
        
        for path_info in paths_info:
            searchable_text = self.get_searchable_text(path_info)
            
            # Create metadata for the document
            metadata = {
                'path': path_info['path'],
                'operations': [op['method'] for op in path_info.get('operations', [])],
                'tags': list(set([tag for op in path_info.get('operations', []) for tag in op.get('tags', [])])),
                'source': 'openapi_spec',
                'source_file': path_info.get('source_file', 'unknown'),
                'source_api': path_info.get('source_api', 'Unknown API'),
                'source_version': path_info.get('source_version', 'Unknown'),
                'openapi_version': path_info.get('openapi_version', 'Unknown')
            }
            
            documents.append({
                'content': searchable_text,
                'metadata': metadata
            })
        
        return documents


def parse_openapi_spec(path: Union[str, Path]) -> List[Dict[str, Any]]:
    """
    Convenience function to parse OpenAPI spec(s) and return searchable documents.
    
    Args:
        path: Path to an OpenAPI specification file or directory containing specs
        
    Returns:
        List of documents ready for embedding and vector storage
    """
    parser = OpenAPIParser()
    parser.load_spec(path)
    return parser.get_all_searchable_texts()


def get_specs_summary(path: Union[str, Path]) -> Dict[str, Any]:
    """
    Get a summary of OpenAPI specifications in a file or directory.
    
    Args:
        path: Path to an OpenAPI specification file or directory
        
    Returns:
        Summary information about the loaded specifications
    """
    parser = OpenAPIParser()
    parser.load_spec(path)
    
    specs_info = parser.get_loaded_specs_info()
    paths_info = parser.get_paths_info()
    
    # Count paths by API
    api_path_counts = {}
    for path_info in paths_info:
        api_name = path_info.get('source_api', 'Unknown API')
        if api_name not in api_path_counts:
            api_path_counts[api_name] = 0
        api_path_counts[api_name] += 1
    
    return {
        'total_specs': len(specs_info),
        'total_paths': len(paths_info),
        'specs': specs_info,
        'api_path_counts': api_path_counts
    }


if __name__ == "__main__":
    # Command-line interface for testing
    import sys
    
    if len(sys.argv) > 1:
        spec_path = sys.argv[1]
    else:
        # Use the default data directory
        spec_path = "data/"
    
    try:
        print(f"🔍 Analyzing: {spec_path}")
        
        if os.path.isdir(spec_path):
            print("📂 Directory mode: Processing multiple OpenAPI specifications")
            summary = get_specs_summary(spec_path)
            print(f"✅ Found {summary['total_specs']} API specifications:")
            for api_name, path_count in summary['api_path_counts'].items():
                print(f"  📝 {api_name}: {path_count} endpoints")
            print(f"🛤️  Total endpoints: {summary['total_paths']}")
            
            # Generate documents
            documents = parse_openapi_spec(spec_path)
            print(f"📄 Generated {len(documents)} searchable documents")
            
        else:
            print("📄 Single file mode: Processing one OpenAPI specification")
            parser = OpenAPIParser()
            specs = parser.load_spec(spec_path)
            
            specs_info = parser.get_loaded_specs_info()
            if specs_info:
                info = specs_info[0]
                print(f"✅ Loaded: {info['title']} (OpenAPI {info['openapi_version']})")
            
            paths_info = parser.get_paths_info()
            print(f"🛤️  Found {len(paths_info)} paths")
            
            # Display searchable documents
            documents = parser.get_all_searchable_texts()
            print(f"📄 Generated {len(documents)} searchable documents")
        
        # Show sample document
        if documents:
            print(f"\n📋 Sample Document:")
            sample_doc = documents[0]
            print(f"Source API: {sample_doc['metadata']['source_api']}")
            print(f"Path: {sample_doc['metadata']['path']}")
            print(f"Operations: {sample_doc['metadata']['operations']}")
            print(f"Content preview: {sample_doc['content'][:300]}...")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()