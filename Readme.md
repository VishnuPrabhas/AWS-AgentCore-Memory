# Make Sure The Packages Are Installed
- bedrock-agentcore>=0.1.0
- bedrock-agentcore-starter-toolkit>=0.1.0
- boto3>=1.34.0
- botocore>=1.34.0
- openai>=1.0.0
- python-dotenv>=1.0.0
- pyyaml>=6.0.1

# Documentation
- AWS Documentation: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory.html
- GitHub Excample Code: https://github.com/awslabs/amazon-bedrock-agentcore-samples/tree/main/01-tutorials/04-AgentCore-memory

# Export The AWS Variables To The Terminal
- Get it from AWS Console 

# Pre-requisite
- It is assumed that a memory is already setup and we have a memory_id.
- To run the example a memory_id is already set up which can be checked in AWS Console.
- `memory_setup.py` script explains on creating a memory_id programatically.
    - To run the `memory_setup.py` script, refer the `config.py` for details of parameters / variables required.

# Run The Python Script
```python demo_agentcore_memory.py```


# Short-Term vs Long-Term Memory What It Means In AgentCore Memory

## Short-Term Memory
**Short-term memory** stores exact conversation turns within a session, enabling:
- Contextual conversation flow
- References to previous questions ("it", "that", "the previous topic")
- Natural dialogue within a single conversation

### Key Features

```
Session Scope:     WITHIN a single session
Storage:           AWS DynamoDB
Retrieval Time:    < 50ms
Format:            Raw message text
Lifespan:          Days (configurable TTL)
Use Case:          "What did you say 2 questions ago?"
```

### Scenarios Included

#### Scenario 1: Within-Session Context
```
Turn 1: "What is Python?"
Turn 2: "What are its main features?"          ← "its" refers to Python ✅
Turn 3: "Is that language good for ML?"        ← "that language" = Python ✅

Result: AI understands all references because SHORT-TERM memory
        provides conversation history within the session.
```

#### Scenario 2: New Session = No Context
```
Session 1: Discussed Python
Session 2: "Tell me more about that language"  ← AI doesn't know ❌

Result: SHORT-TERM memory doesn't cross sessions.
        This shows its limitation!
```

### Code Highlights

```python
# Retrieve short-term memory (conversation history)
events = self.session.list_events(max_results=5)

# Parse and format for LLM
for event in events:
    role = event['message']['role']
    content = event['message']['content']
    messages.append({"role": role, "content": content})

# Send to LLM with context
response = azure_client.chat.completions.create(
    model=deployment,
    messages=[system] + history + [current_question]
)
```

---

## Long-Term Memory
**Long-term memory** extracts semantic insights from conversations, enabling:
- Cross-session personalization
- User profiling over time
- Preference learning
- Contextual awareness beyond current conversation

### Key Features

```
Session Scope:     ACROSS all sessions (same user)
Storage:           Vector Database + DynamoDB
Extraction Time:   30-60 seconds (asynchronous)
Format:            Semantic insights (preferences, facts)
Lifespan:          Months/Years
Use Case:          "What have I learned about this user?"
```

### Complete Flow

#### Day 1 - Session 1: Initial Conversation
```
User: "I prefer detailed, mathematical explanations."
User: "Explain neural networks."
User: "What are activation functions?"

↓
[Background: AWS Bedrock analyzes conversation]
↓
EXTRACTS:
  - User prefers detailed mathematical explanations
  - User is learning machine learning
  - Topics: neural networks, activation functions
↓
[Stored in LONG-TERM memory]
```

#### [Wait 60 seconds for extraction]

#### Day 2 - Session 2: New Session
```
User: "Hi! Can you help me with gradient descent?"

↓
[RETRIEVE LONG-TERM memory]
↓
AI knows:
  - User prefers mathematical explanations ✅
  - User is learning ML ✅
↓
AI Response: Provides detailed, equation-heavy explanation
             tailored to user's preferences!
```

### Code Highlights

```python
# Day 1: Have conversation (stores in short-term)
session1 = session_manager.create_memory_session(
    actor_id="user123",
    session_id="day1_session"
)
session1.add_turns(messages=[...])

# Wait for background extraction
time.sleep(60)

# Day 2: NEW session (short-term is empty)
session2 = session_manager.create_memory_session(
    actor_id="user123",  # Same user!
    session_id="day2_session"  # Different session!
)

# Retrieve LONG-TERM memory (persists across sessions!)
long_term_records = session2.list_long_term_memory_records()

# Build enriched system prompt
system_prompt = f"""
You are a helpful assistant.

User Profile:
{format_long_term_insights(long_term_records)}
"""
```

---

## Quick Comparison

| Aspect | Short-Term Memory | Long-Term Memory |
|--------|-------------------|------------------|
| **What** | Exact conversation text | Semantic insights |
| **When** | Immediate (real-time) | Background (30-60s) |
| **Where** | DynamoDB | Vector DB + DynamoDB |
| **Scope** | Within session | Across sessions |
| **Format** | `"What is PyTorch?"` | `"User prefers PyTorch"` |
| **Example** | Last 5 questions | User preferences |

## Workflow

### Short-Term Memory Flow
```
User Question
    ↓
Query DynamoDB (< 50ms)
    ↓
Get last N conversation turns
    ↓
Format for LLM
    ↓
Send: [system + history + question]
    ↓
Get response
    ↓
Store new turn in DynamoDB
```

### Long-Term Memory Flow
```
Day 1: Conversation
    ↓
Store in SHORT-TERM (DynamoDB)
    ↓
[Background Process]
    ↓
AWS Bedrock analyzes conversation
    ↓
Extract semantic insights
    ↓
Store in LONG-TERM (Vector DB)
    ↓
Day 2: New Session
    ↓
Retrieve LONG-TERM insights
    ↓
Enrich system prompt
    ↓
Personalized responses!
```