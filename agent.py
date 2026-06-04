from google.adk.agents.llm_agent import LlmAgent
from .sub_agents.billing import billing_agent
from .sub_agents.order import order_agent
from .sub_agents.tech import tech_agent                                                                                                             
                                                                                                                                                                     
GEMINI_MODEL = "gemini-2.5-flash"                                                                                                                                   

coordinator_agent = LlmAgent(
    name="SupportCoordinator",
    model=GEMINI_MODEL,
    instruction="""
    Classifies queries and delegates to specialists: Use Billing agent for payment issues, Tech agent for technical problems,
    Order Agent for order status, and if uncertain go and escalate to a human.
    """,
    description="Main support coordinator.",
    sub_agents=[billing_agent, tech_agent, order_agent]
)

root_agent = coordinator_agent