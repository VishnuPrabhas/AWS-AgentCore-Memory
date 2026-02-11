"""
Configuration settings for AWS AgentCore Memory
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# AWS Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_PROFILE = os.getenv("AWS_PROFILE", "default")

# Memory Configuration
# Give a name to the memory
MEMORY_NAME = os.getenv("MEMORY_NAME", "AgentCoreMemoryTest")
# The Description of the memory
MEMORY_DESCRIPTION = "Test Run Of AWS AgentCore Memory capabilities"

# Strategy Configuration
# Semantic Strategy is used to extract the long term memory
SEMANTIC_STRATEGY_NAME = "SemanticLongTermMemory"
SEMANTIC_NAMESPACE = "/strategies/{memoryStrategyId}/actors/{actorId}"

# Session Configuration
# The Actor ID is the user id
DEFAULT_ACTOR_ID = "test_user"
DEFAULT_SESSION_PREFIX = "session"

# Timing Configuration
# seconds to wait for extraction once the session is ended
LONG_TERM_MEMORY_EXTRACTION_WAIT = 60  

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
ENABLE_VERBOSE_LOGGING = os.getenv("ENABLE_VERBOSE_LOGGING", "false").lower() == "true"

