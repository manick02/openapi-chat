"""
Example script demonstrating how to use the OpenAPI parser
to create embeddings for vector storage.
"""

import os
from pathlib import Path
from src.parsers import OpenAPIParser


def main():
    """Demonstrate OpenAPI parsing and document preparation for RAG."""
    
    # Path to our sample OpenAPI spec
    spec_path = Path(__file__).parent / "data" / "cats-api.yaml"
    
    print("🐱 OpenAPI Chat - RAG Document Preparation Demo")
    print("=" * 50)
    
    # Initialize parser
    parser = OpenAPIParser()
    
    try:
        # Load the OpenAPI specification
        print(f"📝 Loading OpenAPI spec from: {spec_path}")
        spec = parser.load_spec(spec_path)
        print(f"✅ Successfully loaded OpenAPI {parser.openapi_version} specification")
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
            print("─" * 40)
            
            print(f"\n🏷️  Document Metadata:")
            for key, value in first_doc['metadata'].items():
                print(f"   • {key}: {value}")
        
        # Show what would be embedded
        print(f"\n🔮 Ready for Vector Storage:")
        print(f"   • Total documents: {len(documents)}")
        print(f"   • Average content length: {sum(len(doc['content']) for doc in documents) // len(documents)} characters")
        print(f"   • Ready for FAISS/Chroma embedding!")
        
        # Simulate what questions could be answered
        print(f"\n❓ Example questions this RAG system could answer:")
        questions = [
            "How do I create a new cat?",
            "What are the available cat colors?",
            "How can I filter cats by age?",
            "What's the difference between PUT and PATCH for updating cats?",
            "What fields are required when creating a cat?",
            "How do I get a cat's medical history?",
            "What HTTP status codes does the API return?",
        ]
        
        for q in questions:
            print(f"   • {q}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())