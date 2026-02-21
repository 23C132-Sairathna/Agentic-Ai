import logging
import os
from time import sleep
from typing import AsyncGenerator, List, Any
from typing_extensions import override
from google.adk.agents import LlmAgent, BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.adk.tools import FunctionTool
from tools import get_tools_list, McpClient

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define Prompts
DEV_PROMPT = """You are a Java Developer Agent.
Your process:
0. Change your current working directory to ./output folder via the tools.
1. Understand the requirement from the session state (problem statement).
2. Write/Update Java code using `write_file_tool`.
3. Compile using `compile`.
4. Fix compilation errors if any.
5. Verify it runs using `run` tool.
6. Once satisfied, generate a response summarizing the file created and its status.
"""

REVIEWER_PROMPT = """You are a Code Review Agent.
You are currently reviewing: {review_target}.

If `review_target` is 'code':
    Review the source code for:
    - Correctness, Style (standard Java conventions), Efficiency, Error handling.
If `review_target` is 'tests':
    Review the unit tests for:
    - Coverage of edge cases.
    - Correct assertions.
    - Readability.

[Code Review Rules]
Irrespective of the target, all variable names should be in alternate case (e.g., MyVaRiAbLe).
Always review the code from the corresponding file. Not from context. Use `read_file_tool` to read a file.

If issues found, report them clearly. If approved, start your response with "APPROVED".
"""

TESTER_PROMPT = """You are a Tester Agent.
1. Write unit tests (e.g., using a simple Main class or JUnit if available on classpath, assume simple main-based testing for now).
2. Compile and Run tests.
3. Fix tests or report bugs in main code.
4. Ensure all tests pass.
"""

# add delays of upto 15 seconds to stay within free-tier limits.
DELAY_PER_EVENT_SECS = 1

def throttle_event_processing(event: Any):
    print(event)
    sleep(DELAY_PER_EVENT_SECS)

def create_llm_agent(role: str, tools: List[FunctionTool]) -> LlmAgent:
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
    if role == "developer":
        return LlmAgent(name="Developer", model=model, instruction=DEV_PROMPT, tools=tools)
    elif role == "reviewer":
        return LlmAgent(name="Reviewer", model=model, instruction=REVIEWER_PROMPT, tools=tools)
    elif role == "tester":
        return LlmAgent(name="Tester", model=model, instruction=TESTER_PROMPT, tools=tools)
    else:
        raise ValueError("Unknown role")

class CodingTeamAgent(BaseAgent):
    """
    Custom orchestrator agent for the coding workflow:
    Developer -> Reviewer (Loop) -> Tester -> Reviewer (for tests) -> Done
    """
    developer: LlmAgent
    reviewer: LlmAgent
    tester: LlmAgent
    
    # model_config = {"arbitrary_types_allowed": True} # Pydantic config if needed by ADK version

    def __init__(self, name: str, developer: LlmAgent, reviewer: LlmAgent, tester: LlmAgent):
        # Pass sub-agents to super for framework awareness
        super().__init__(
            name=name,
            sub_agents=[developer, reviewer, tester],
            developer=developer,
            reviewer=reviewer,
            tester=tester
        )
        self.developer = developer
        self.reviewer = reviewer
        self.tester = tester

    @override
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        logger.info(f"[{self.name}] Starting coding workflow state machine.")
        
        # Initialize state if not present
        if "workflow_state" not in ctx.session.state:
            ctx.session.state["workflow_state"] = "DEVELOPER"
        
        problem = ctx.session.state.get("problem_statement", "No problem statement found.")
        
        while ctx.session.state["workflow_state"] != "DONE":
            current_state = ctx.session.state["workflow_state"]
            logger.info(f"[{self.name}] Current State: {current_state}")
            
            if current_state == "DEVELOPER":
                ctx.session.state["review_target"] = "code"
                logger.info(f"[{self.name}] Running Developer...")
                async for event in self.developer.run_async(ctx):
                    throttle_event_processing(event)
                    yield event
                ctx.session.state["workflow_state"] = "CODE_REVIEW"
                
            elif current_state == "CODE_REVIEW":
                logger.info(f"[{self.name}] Running Code Review...")
                review_feedback = ""
                async for event in self.reviewer.run_async(ctx):
                    throttle_event_processing(event)
                    yield event
                    if event.is_final_response() and event.content and event.content.parts:
                        review_feedback += event.content.parts[0].text or ""
                
                if "APPROVED" in review_feedback.upper():
                    logger.info(f"[{self.name}] Code Approved!")
                    ctx.session.state["workflow_state"] = "TESTER"
                else:
                    logger.info(f"[{self.name}] Code Rejected. Back to Developer.")
                    ctx.session.state["workflow_state"] = "DEVELOPER"
                    
            elif current_state == "TESTER":
                ctx.session.state["review_target"] = "tests"
                logger.info(f"[{self.name}] Running Tester...")
                async for event in self.tester.run_async(ctx):
                    throttle_event_processing(event)
                    yield event
                ctx.session.state["workflow_state"] = "TEST_REVIEW"
                
            elif current_state == "TEST_REVIEW":
                logger.info(f"[{self.name}] Running Test Review...")
                review_feedback = ""
                async for event in self.reviewer.run_async(ctx):
                    throttle_event_processing(event)
                    yield event
                    if event.is_final_response() and event.content and event.content.parts:
                        review_feedback += event.content.parts[0].text or ""
                
                if "APPROVED" in review_feedback.upper():
                    logger.info(f"[{self.name}] Tests Approved!")
                    ctx.session.state["workflow_state"] = "DONE"
                else:
                    logger.info(f"[{self.name}] Tests Rejected. Back to Tester.")
                    ctx.session.state["workflow_state"] = "TESTER"
            
            else:
                logger.error(f"Unknown state: {current_state}")
                break

        logger.info(f"[{self.name}] Workflow Finished.")
