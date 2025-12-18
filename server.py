# rename .env.example to .env and add the following:
# SERPER_API_KEY=your_serper_api_key
# OPENAI_API_KEY=your_openai_api_key
# OPENROUTER_API_KEY=your_openrouter_api_key

from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

from crewai import Crew, Agent, Task, LLM
import litserve as ls
from crewai_tools import SerperDevTool

# Configure LLM to use OpenRouter
# Set OPENROUTER_API_KEY in your .env file
openrouter_key = os.getenv("OPENROUTER_API_KEY")

# SIMPLE MODE: For testing without waiting for agents
SIMPLE_MODE = os.getenv("SIMPLE_MODE", "false").lower() == "true"

if openrouter_key and not SIMPLE_MODE:
    # Use OpenRouter with proper configuration
    llm = LLM(
        model="gpt-3.5-turbo",
        api_key=openrouter_key,
        base_url="https://openrouter.ai/api/v1"
    )
else:
    # Fallback to default or simple mode
    llm = None

# Mock output class for SIMPLE MODE (must be module-level for serialization)
class MockCrewOutput:
    def __init__(self, text):
        self.raw = text
    def __str__(self):
        return self.raw

class AgenticRAGAPI(ls.LitAPI):
    def setup(self, device):
        if SIMPLE_MODE:
            # Simple mode - instant responses for testing
            print("⚡ Running in SIMPLE MODE - instant responses for testing")
            self.crew = None
            return
            
        researcher_agent = Agent(
            role="Researcher",
            goal="Research about the user's query and generate insights",
            backstory="You are a helpful assistant that can answer questions about the document.",
            verbose=True,
            tools=[SerperDevTool()],
            **({"llm": llm} if llm else {})
        )

        writer_agent = Agent(
            role="Writer",
            goal="Use the available insights to write a concise and informative response to the user's query",
            backstory="You are a helpful assistant that can write a report about the user's query",
            verbose=True,
            **({"llm": llm} if llm else {})
        )
        
        researcher_task = Task(
            description="Research about the user's query and generate insights: {query}",
            expected_output="A concise and informative report about the user's query",
            agent=researcher_agent,
        )

        writer_task = Task(
            description="Use the available insights to write a concise and informative response to the user's query: {query}",
            expected_output="A concise and informative response to the user's query",
            agent=writer_agent,
        )
        
        self.crew = Crew(
            agents=[researcher_agent, writer_agent],
            tasks=[researcher_task, writer_task],
            verbose=True,
        )

    def decode_request(self, request):
        return request["query"]

    def predict(self, query):
        try:
            if SIMPLE_MODE:
                # Return instant test response as a dict to avoid serialization issues
                response_text = f"[SIMPLE MODE] Test response for query: '{query}'. This is a placeholder response to verify the system is working. To enable full AI agents, set SIMPLE_MODE=false in your .env file and ensure OPENROUTER_API_KEY is configured."
                # Return as dict with 'raw' key to match expected format
                return {"raw": response_text}
            
            if not hasattr(self, 'crew') or self.crew is None:
                return {"raw": "Error: Crew not initialized. Please check your configuration."}
            
            result = self.crew.kickoff(inputs={"query": query})
            # If result has raw attribute, convert to dict
            if hasattr(result, 'raw'):
                return {"raw": result.raw}
            # If it's already a dict, return as is
            elif isinstance(result, dict):
                return result
            # Otherwise convert to string
            else:
                return {"raw": str(result)}
        except Exception as e:
            # Return error as dict to avoid serialization issues
            error_msg = f"Error in predict: {str(e)}"
            print(f"ERROR in predict: {error_msg}")
            import traceback
            traceback.print_exc()
            return {"raw": error_msg}

    def encode_response(self, output):
        # Output from predict is already in the right format
        # Just wrap it in the expected structure
        if isinstance(output, dict):
            return {"output": output}
        else:
            # Fallback: convert to dict format
            return {"output": {"raw": str(output)}}


if __name__ == "__main__":
    api = AgenticRAGAPI()
    server = ls.LitServer(api)
    
    # Add health endpoint using the underlying FastAPI app
    try:
        # LitServe uses FastAPI internally, try to access it
        if hasattr(server, '_app') or hasattr(server, 'app'):
            app = getattr(server, '_app', None) or getattr(server, 'app', None)
            if app:
                @app.get("/health")
                def health():
                    return {"status": "healthy", "mode": "simple" if SIMPLE_MODE else "full"}
        else:
            # Alternative: Add route after server is created
            # This will be handled by LitServe's default routing if available
            pass
    except Exception as e:
        print(f"Note: Could not add custom health endpoint: {e}")
        print("Health check will use default LitServe endpoints")
    
    print("=" * 60)
    print("🚀 Agentic RAG LitServe API Server")
    print("=" * 60)
    print(f"📡 Server running on: http://localhost:8000")
    print(f"⚡ Mode: {'SIMPLE MODE (testing)' if SIMPLE_MODE else 'FULL MODE (AI agents enabled)'}")
    print("=" * 60)
    print("\n⚠️  Make sure to start the web app with: python app.py\n")
    
    server.run(port=8000)