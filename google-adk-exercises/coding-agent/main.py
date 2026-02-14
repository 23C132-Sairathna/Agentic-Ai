import asyncio
import os
import sys
import logging

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents import create_llm_agent, CodingTeamAgent
from tools import McpClient, get_tools_list

# Configure Logging
logging.basicConfig(level=logging.ERROR) # Less verbose for main output
logger = logging.getLogger(__name__)

load_dotenv()

APP_NAME = "coding_agent_app"
USER_ID = "user_1"
SESSION_ID = "session_1"

async def main():
    # Initialize MCP Client
    mcp_client = McpClient()
    print("Connecting to MCP Server...")
    try:
        await mcp_client.connect()
        print("Connected to Java Compiler MCP!")
    except Exception as e:
        print(f"Failed to connect to MCP Server: {e}")
        return

    try:
        # Create Tools List
        tools = get_tools_list(mcp_client)

        # Create Agents
        developer = create_llm_agent("developer", tools)
        reviewer = create_llm_agent("reviewer", tools)
        tester = create_llm_agent("tester", tools)

        # Create Custom Orchestrator
        coding_team = CodingTeamAgent("CodingTeam", developer, reviewer, tester)

        # Setup Session
        session_service = InMemorySessionService()
        
        if len(sys.argv) > 1:
            problem = " ".join(sys.argv[1:])
        else:
            problem = "Create a Calculator class in Calculator.java that handles integer addition and subtraction. Have a main function in the same class to run and test."

        initial_state = {"problem_statement": problem}
        
        print(f"\nStarting workflow for: {problem}\n")

        # Create Session
        await session_service.create_session(
            app_name=APP_NAME, 
            user_id=USER_ID, 
            session_id=SESSION_ID, 
            state=initial_state
        )

        # Setup Runner
        runner = Runner(
            agent=coding_team,
            app_name=APP_NAME,
            session_service=session_service
        )

        # Run
        # We send a "Start" message to kick things off. 
        # The CodingTeamAgent could also ignore the message and just look at state, 
        # but passing a message is standard invocation.
        content = types.Content(role='user', parts=[types.Part(text=f"Start coding task: {problem}")])
        
        async for event in runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content):
            # We can stream the output if we want
            if event.content and event.content.parts:
                author = event.author or "Agent"
                text = event.content.parts[0].text or ""
                if text.strip():
                    print(f"\n[{author}]: {text}")
            
        print("\nWorkflow Complete!")

    finally:
        await mcp_client.close()

if __name__ == "__main__":
    asyncio.run(main())
