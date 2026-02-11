# ####################
# # Requirements

# # AWS Bedrock AgentCore Memory
# bedrock-agentcore>=0.1.0
# bedrock-agentcore-starter-toolkit>=0.1.0

# # AWS SDK
# boto3>=1.34.0
# botocore>=1.34.0

# # Azure OpenAI
# openai>=1.0.0
# ####################

"""
Sample Chatbot with AWS AgentCore Memory
==============================================
A chatbot with short-term and long-term memory capabilities.
"""
# Imports
import os
import uuid
from openai import AzureOpenAI
from bedrock_agentcore.memory.session import MemorySessionManager
from bedrock_agentcore.memory.constants import ConversationalMessage, MessageRole

# Configuration
AZURE_OPENAI_API_KEY = ""
AZURE_OPENAI_ENDPOINT = ""
AZURE_OPENAI_DEPLOYMENT = ""
AZURE_OPENAI_API_VERSION = "2024-02-01"
AWS_REGION = "us-east-1"
MEMORY_ID = "AgentCoreMemoryTest-9cXXgNHzDm" # Test Memory ID --> Check this in AWS Console


class MemoryChatbot:
    """Chatbot with complete memory integration."""
    
    def __init__(self, memory_id, user_id):
        self.memory_id = memory_id
        self.user_id = user_id
        self.session_id = None
        self.session = None
        self.turn_count = 0
        
        self.azure_client = AzureOpenAI(
            api_key=AZURE_OPENAI_API_KEY,
            api_version=AZURE_OPENAI_API_VERSION,
            azure_endpoint=AZURE_OPENAI_ENDPOINT
        )
        self.deployment = AZURE_OPENAI_DEPLOYMENT
        
        self.session_manager = MemorySessionManager(
            memory_id=memory_id,
            region_name=AWS_REGION
        )
    
    def start_session(self, session_id=None):
        """Start a new conversation session."""
        if session_id is None:
            session_id = f"session_{uuid.uuid4().hex[:8]}"
        
        self.session_id = session_id
        self.session = self.session_manager.create_memory_session(
            actor_id=self.user_id,
            session_id=session_id
        )
        self.turn_count = 0
        
        long_term = self.get_long_term_memory()
        if long_term:
            print(f"✅ Found {len(long_term)} long-term insight(s) about you!")
        
        return session_id
    
    def get_short_term_memory(self, max_turns=10):
        """Retrieve conversation history from current session."""
        if self.session is None:
            return []
        
        try:
            events = self.session.list_events(max_results=max_turns * 2)
            
            messages = []
            for event in events:
                payload = event.get('payload', [])
                for item in payload:
                    conversational = item.get('conversational', {})
                    role = conversational.get('role', '').lower()
                    content_obj = conversational.get('content', {})
                    content = content_obj.get('text', '')
                    
                    if role and content:
                        if role == 'user':
                            messages.append({"role": "user", "content": content})
                        elif role == 'assistant':
                            messages.append({"role": "assistant", "content": content})
            
            messages.reverse()
            return messages
        except:
            return []
    
    def get_long_term_memory(self):
        """Retrieve user insights from all previous sessions."""
        if self.session is None:
            return []
        
        try:
            records = self.session.list_long_term_memory_records(namespace_prefix="/")
            return records
        except:
            return []
    
    def format_long_term_context(self, records):
        """Format long-term insights for system prompt."""
        if not records:
            return ""
        
        insights = ["\n\n=== USER PROFILE ==="]
        for record in records:
            content = record.get('data', {}).get('content', '')
            if content:
                insights.append(f"• {content}")
        insights.append("=== Use this to personalize responses ===")
        
        return "\n".join(insights)
    
    def chat(self, user_question):
        """Process a user question with complete memory."""
        if self.session is None:
            raise RuntimeError("No session started!")
        
        self.turn_count += 1
        
        history_messages = self.get_short_term_memory()
        long_term_records = self.get_long_term_memory()
        long_term_context = self.format_long_term_context(long_term_records)
        
        system_content = "You are a helpful, friendly AI assistant."
        if long_term_context:
            system_content += long_term_context
        
        # system+history+new_user_input
        messages = [{"role": "system", "content": system_content}]
        messages.extend(history_messages)
        messages.append({"role": "user", "content": user_question})
        
        try:
            response = self.azure_client.chat.completions.create(
                model=self.deployment,
                messages=messages,
                temperature=0.25,
                max_tokens=300
            )
            llm_response = response.choices[0].message.content
        except Exception as e:
            error_msg = str(e)
            print(f"\n⚠️  LLM Error: {error_msg}\n")
            if "Connection" in error_msg or "timeout" in error_msg.lower():
                return "Connection error. Please check your network and Azure OpenAI credentials."
            elif "API key" in error_msg or "Unauthorized" in error_msg:
                return "Authentication error. Please check your Azure OpenAI API key."
            elif "quota" in error_msg.lower() or "rate" in error_msg.lower():
                return "Rate limit or quota exceeded. Please try again later."
            else:
                return f"Error: {error_msg}"
        
        self.session.add_turns(
            messages=[
                ConversationalMessage(user_question, MessageRole.USER),
                ConversationalMessage(llm_response, MessageRole.ASSISTANT)
            ]
        )
        
        return llm_response
    
    def show_statistics(self):
        """Display conversation statistics."""
        short_term = self.get_short_term_memory(max_turns=100)
        long_term = self.get_long_term_memory()
        
        print(f"\n{'='*70}")
        print("STATISTICS")
        print(f"{'='*70}")
        print(f"Session ID: {self.session_id}")
        print(f"User ID: {self.user_id}")
        print(f"Turns: {self.turn_count}")
        print(f"Short-term messages: {len(short_term)}")
        print(f"Long-term insights: {len(long_term)}")
        print(f"{'='*70}\n")
    
    def show_memory(self):
        """Display what AI knows about the user."""
        long_term = self.get_long_term_memory()
        
        print(f"\n{'='*70}")
        print("MEMORY")
        print(f"{'='*70}")
        
        if long_term:
            for i, record in enumerate(long_term, 1):
                content = record.get('data', {}).get('content', '')
                if content:
                    print(f"{i}. {content}")
        else:
            print("No long-term insights yet.")
        
        print(f"{'='*70}\n")


def main():
    """Main chat loop."""
    print("\n" + "="*70)
    print("CHATBOT WITH COMPLETE MEMORY")
    print("="*70 + "\n")
    
    user_input = input("User ID (or press Enter for random): ").strip() # Use test-vp-local for testing long term memory, else use a new one 1st trail will be short term memory only
    # Once the session is ended, the long term memory will be saved. And for next session, the long term memory will be used, only when new user id is provided.
    user_id = user_input if user_input else f"user_{uuid.uuid4().hex[:6]}"
    
    chatbot = MemoryChatbot(memory_id=MEMORY_ID, user_id=user_id)
    chatbot.start_session()
    
    print(f"\n✅ Session started: {chatbot.session_id}")
    print("\nCommands: 'stats', 'memory', 'new', 'quit'\n")
    
    while True:
        try:
            user_message = input("YOU: ").strip()
            
            if not user_message:
                continue
            
            if user_message.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!\n")
                break
            
            elif user_message.lower() == 'new':
                chatbot.start_session()
                print(f"\n✅ New session: {chatbot.session_id}\n")
                continue
            
            elif user_message.lower() == 'stats':
                chatbot.show_statistics()
                continue
            
            elif user_message.lower() == 'memory':
                chatbot.show_memory()
                continue
            
            response = chatbot.chat(user_message)
            print(f"\nAI: {response}\n")
            print("-"*70 + "\n")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!\n")
            break
        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main()

