"""
Example script demonstrating how to use the OpenAPI parser
to create embeddings for vector storage - now with multi-spec support!
"""

import os
from pathlib import Path
from src.parsers import OpenAPIParser, parse_openapi_spec, get_specs_summary


def demo_single_spec():
    """Demonstrate parsing a single OpenAPI specification."""
    print("🐱 Single API Specification Demo")
    print("=" * 50)
    
    # Path to our sample OpenAPI spec
    spec_path = Path(__file__).parent / "data" / "cats-api.yaml"
    
    # Initialize parser
    parser = OpenAPIParser()
    
    # Load the OpenAPI specification
    print(f"📝 Loading OpenAPI spec from: {spec_path}")
    specs = parser.load_spec(spec_path)
    spec = specs[0]  # Single spec returns list with one item
    
    print(f"✅ Successfully loaded OpenAPI {spec.get('openapi', spec.get('swagger', 'unknown'))} specification")
    print(f"📚 API Title: {spec.get('info', {}).get('title', 'Unknown')}")
    print(f"📄 API Description: {spec.get('info', {}).get('description', 'No description')[:100]}...")
    
    # Get all paths information
    paths_info = parser.get_paths_info()
    print(f"\n🛤️  Found {len(paths_info)} API paths:")
    
    for i, path_info in enumerate(paths_info, 1):
        operations = [op['method'] for op in path_info.get('operations', [])]
        print(f"  {i}. {path_info['path']} - {', '.join(operations)}")
    
    # Get searchable documents for RAG
    print(f"\n📖 Preparing documents for RAG processing...")
    documents = parser.get_all_searchable_texts()
    
    print(f"✅ Generated {len(documents)} searchable documents")
    
    # Display detailed information for the first document
    if documents:
        first_doc = documents[0]
        print(f"\n📋 Sample Document (Path: {first_doc['metadata']['path']}):")
        print("─" * 40)
        print(first_doc['content'][:500] + "..." if len(first_doc['content']) > 500 else first_doc['content'])
    
    return documents


def demo_multiple_specs():
    """Demonstrate parsing multiple OpenAPI specifications from a directory."""
    print("\n\n🌟 Multiple API Specifications Demo")
    print("=" * 50)
    
    # Path to directory containing multiple specs
    specs_dir = Path(__file__).parent / "data"
    
    # Get summary of all available specs
    print(f"📂 Analyzing directory: {specs_dir}")
    summary = get_specs_summary(specs_dir)
    
    print(f"✅ Found {summary['total_specs']} API specifications:")
    for api_name, path_count in summary['api_path_counts'].items():
        print(f"  📝 {api_name}: {path_count} endpoints")
    
    print(f"\n🛤️  Total endpoints across all APIs: {summary['total_paths']}")
    
    # Load all specs using the parser
    parser = OpenAPIParser()
    specs = parser.load_spec(specs_dir)
    
    print(f"\n📊 Loaded specifications details:")
    specs_info = parser.get_loaded_specs_info()
    for i, info in enumerate(specs_info, 1):
        print(f"  {i}. {info['title']} (v{info['version']}) - {info['file_name']}")
    
    # Get all paths from all APIs
    all_paths = parser.get_paths_info()
    print(f"\n🌐 All API paths combined ({len(all_paths)} total):")
    
    # Group by API for better display
    paths_by_api = {}
    for path_info in all_paths:
        api_name = path_info['source_api']
        if api_name not in paths_by_api:
            paths_by_api[api_name] = []
        paths_by_api[api_name].append(path_info)
    
    for api_name, paths in paths_by_api.items():
        print(f"\n  📱 {api_name}:")
        for path_info in paths:
            operations = [op['method'] for op in path_info.get('operations', [])]
            print(f"    • {path_info['path']} - {', '.join(operations)}")
    
    # Generate searchable documents from all APIs
    print(f"\n📖 Preparing documents for multi-API RAG processing...")
    all_documents = parser.get_all_searchable_texts()
    
    print(f"✅ Generated {len(all_documents)} searchable documents from all APIs")
    
    # Show document distribution by API
    docs_by_api = {}
    for doc in all_documents:
        api_name = doc['metadata']['source_api']
        docs_by_api[api_name] = docs_by_api.get(api_name, 0) + 1
    
    print(f"\n📊 Document distribution:")
    for api_name, doc_count in docs_by_api.items():
        print(f"  📄 {api_name}: {doc_count} documents")
    
    # Show sample document with multi-API context
    if all_documents:
        sample_doc = all_documents[0]
        print(f"\n📋 Sample Multi-API Document:")
        print(f"Source API: {sample_doc['metadata']['source_api']}")
        print(f"Path: {sample_doc['metadata']['path']}")
        print("─" * 60)
        print(sample_doc['content'][:400] + "..." if len(sample_doc['content']) > 400 else sample_doc['content'])
    
    return all_documents


def demo_convenience_functions():
    """Demonstrate the convenience functions for quick processing."""
    print("\n\n⚡ Convenience Functions Demo")
    print("=" * 50)
    
    specs_dir = Path(__file__).parent / "data"
    
    # Quick document generation
    print("🚀 Using parse_openapi_spec() for instant document generation:")
    documents = parse_openapi_spec(specs_dir)
    print(f"✅ Generated {len(documents)} documents in one call")
    
    # Quick summary
    print("\n📊 Using get_specs_summary() for instant overview:")
    summary = get_specs_summary(specs_dir)
    print(f"📈 Summary: {summary['total_specs']} APIs, {summary['total_paths']} endpoints")
    
    return documents


def main():
    """Run all demonstration functions."""
    print("🎯 OpenAPI Chat - Enhanced RAG Document Preparation Demo")
    print("🌟 Now with Multi-Specification Support!")
    print("=" * 70)
    
    try:
        # Demo 1: Single specification
        single_docs = demo_single_spec()
        
        # Demo 2: Multiple specifications
        multi_docs = demo_multiple_specs()
        
        # Demo 3: Convenience functions
        convenience_docs = demo_convenience_functions()
        
        print(f"\n\n🎉 Demo completed successfully!")
        print(f"📚 Ready for RAG: {len(convenience_docs)} searchable documents prepared")
        print("💡 Next steps: Integrate with LangChain and vector storage for full RAG pipeline")
        
        return 0
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())