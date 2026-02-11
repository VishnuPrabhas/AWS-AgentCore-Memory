"""
Basic Memory Setup
Demonstrates how to create and configure an AgentCore Memory resource
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bedrock_agentcore_starter_toolkit.operations.memory.manager import MemoryManager
from bedrock_agentcore_starter_toolkit.operations.memory.models.strategies import SemanticStrategy
from utils.memory_helper import MemoryHelper
import config


def main():
    """Create and configure a basic memory resource"""
    
    print("="*70)
    print("AWS AgentCore Memory: Basic Memory Setup")
    print("="*70)
    
    # Step 1: Initialize Memory Manager
    print("Initializing Memory Manager...")
    memory_manager = MemoryManager(region_name=config.AWS_REGION)
    helper = MemoryHelper(memory_manager, region_name=config.AWS_REGION)
    print(f"Memory Manager initialized for region: {config.AWS_REGION}")
    
    # Step 2: List existing memories (if any)
    print("Listing existing memory resources...")
    existing_memories = helper.list_all_memories()
    if existing_memories:
        print(f"Found {len(existing_memories)} existing memory resource(s):")
        for memory in existing_memories:
            print(f"  - Name: {memory.get('name', 'N/A')}")
            print(f"    ID: {memory.get('id', 'N/A')}")
            print(f"    Description: {memory.get('description', 'N/A')}")
    else:
        print("No existing memory resources found")
    
    # Step 3: Create Memory Resource with Semantic Strategy
    print("Creating memory resource with semantic strategy...")
    # Code → MemoryManager → boto3 → AWS API → AgentCore Memory Service
    
    semantic_strategy = SemanticStrategy(
        name=config.SEMANTIC_STRATEGY_NAME,
        namespaces=[config.SEMANTIC_NAMESPACE],
    )
    
    memory = helper.create_or_get_memory(
        name=config.MEMORY_NAME,
        description=config.MEMORY_DESCRIPTION,
        strategies=[semantic_strategy]
    )
    
    print(f"Memory resource created/retrieved:")
    print(f"  - Name: {memory.get('name')}")
    print(f"  - ID: {memory.get('id')}")
    print(f"  - Description: {memory.get('description')}")
    
    # Step 4: Display configuration details
    print("\nMemory Configuration Details:")
    print(f"  - Region: {config.AWS_REGION}")
    print(f"  - Strategy: {config.SEMANTIC_STRATEGY_NAME}")
    print(f"  - Namespace Pattern: {config.SEMANTIC_NAMESPACE}")
    
    # Save memory ID for other examples
    memory_id_file = os.path.join(os.path.dirname(__file__), '..', '.memory_id')
    with open(memory_id_file, 'w') as f:
        f.write(memory.get('id'))
    print(f"\nMemory ID saved to .memory_id file for use in other examples")
    
    print("\n" + "="*70)
    print("Memory setup complete!")
    print("="*70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

