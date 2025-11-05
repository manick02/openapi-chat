"""
OpenAPI specification parser for extracting path information.

This module provides functionality to parse OpenAPI 3.x and Swagger 2.0 specifications
and extract path objects that can be used for creating embeddings and storing in vector stores.
"""

import yaml
import json
from typing import Dict, List, Any, Optional, Union
from pathlib import Path


class OpenAPIParser:
    """Parser for OpenAPI specifications to extract path information for RAG processing."""
    
    def __init__(self):
        self.spec: Optional[Dict[str, Any]] = None
        self.openapi_version: Optional[str] = None
    
    def load_spec(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Load OpenAPI specification from a file.
        
        Args:
            file_path: Path to the OpenAPI specification file (JSON or YAML)
            
        Returns:
            The loaded OpenAPI specification as a dictionary
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file format is not supported or invalid
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"OpenAPI spec file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() in ['.yaml', '.yml']:
                    self.spec = yaml.safe_load(f)
                elif file_path.suffix.lower() == '.json':
                    self.spec = json.load(f)
                else:
                    # Try to parse as YAML first, then JSON
                    content = f.read()
                    try:
                        self.spec = yaml.safe_load(content)
                    except yaml.YAMLError:
                        self.spec = json.loads(content)
                        
        except (yaml.YAMLError, json.JSONDecodeError) as e:
            raise ValueError(f"Invalid OpenAPI specification format: {e}")
        
        # Validate basic structure
        if not isinstance(self.spec, dict):
            raise ValueError("OpenAPI specification must be a dictionary")
        
        # Determine OpenAPI version
        if 'openapi' in self.spec:
            self.openapi_version = self.spec['openapi']
        elif 'swagger' in self.spec:
            self.openapi_version = self.spec['swagger']
        else:
            raise ValueError("Invalid OpenAPI specification: missing 'openapi' or 'swagger' field")
        
        return self.spec
    
    def get_paths_info(self) -> List[Dict[str, Any]]:
        """
        Extract all path information from the loaded OpenAPI specification.
        
        Returns:
            List of dictionaries containing path information suitable for embedding
            
        Raises:
            ValueError: If no specification is loaded
        """
        if not self.spec:
            raise ValueError("No OpenAPI specification loaded. Call load_spec() first.")
        
        paths_info = []
        paths = self.spec.get('paths', {})
        
        for path, path_item in paths.items():
            # Extract path-level information
            path_info = {
                'path': path,
                'full_path': path,
                'path_summary': path_item.get('summary', ''),
                'path_description': path_item.get('description', ''),
                'operations': []
            }
            
            # Extract operation information for each HTTP method
            http_methods = ['get', 'post', 'put', 'patch', 'delete', 'head', 'options', 'trace']
            
            for method in http_methods:
                if method in path_item:
                    operation = path_item[method]
                    operation_info = self._extract_operation_info(path, method, operation)
                    path_info['operations'].append(operation_info)
            
            # Add path info even if no operations (for documentation purposes)
            paths_info.append(path_info)
        
        return paths_info
    
    def _extract_operation_info(self, path: str, method: str, operation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract detailed information from an operation.
        
        Args:
            path: The API path
            method: HTTP method
            operation: Operation dictionary from OpenAPI spec
            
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
        Get all path information as searchable text documents.
        
        Returns:
            List of dictionaries with 'content' and 'metadata' for each path
        """
        if not self.spec:
            raise ValueError("No OpenAPI specification loaded. Call load_spec() first.")
        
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
                'openapi_version': self.openapi_version
            }
            
            documents.append({
                'content': searchable_text,
                'metadata': metadata
            })
        
        return documents


def parse_openapi_spec(file_path: Union[str, Path]) -> List[Dict[str, Any]]:
    """
    Convenience function to parse an OpenAPI spec and return searchable documents.
    
    Args:
        file_path: Path to the OpenAPI specification file
        
    Returns:
        List of documents ready for embedding and vector storage
    """
    parser = OpenAPIParser()
    parser.load_spec(file_path)
    return parser.get_all_searchable_texts()


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) > 1:
        spec_path = sys.argv[1]
    else:
        # Use the default cats API spec
        spec_path = "../../data/cats-api.yaml"
    
    try:
        parser = OpenAPIParser()
        parser.load_spec(spec_path)
        
        print(f"Loaded OpenAPI {parser.openapi_version} specification")
        print(f"Found {len(parser.get_paths_info())} paths")
        
        # Display searchable documents
        documents = parser.get_all_searchable_texts()
        for i, doc in enumerate(documents):
            print(f"\n--- Document {i+1} ---")
            print(f"Path: {doc['metadata']['path']}")
            print(f"Operations: {doc['metadata']['operations']}")
            print(f"Content preview: {doc['content'][:200]}...")
            
    except Exception as e:
        print(f"Error: {e}")