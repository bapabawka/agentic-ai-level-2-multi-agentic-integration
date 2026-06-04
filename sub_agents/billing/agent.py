from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools import FunctionTool
import json                                                                                                                                                        
from pathlib import Path                                                                                                                                           
                                                                                                                                                                     
DATA_DIR = Path(__file__).parent.parent.parent / "data"
GEMINI_MODEL = "gemini-2.5-flash"                                                                                                                                   
                                                                                                                                                                                                                                                                                                                         
async def query_policies(policy_id: str = None, keyword: str = None) -> dict:
  """                                                                                                                                                            
  Query the policy database. Provide policy_id to fetch a specific policy (e.g. 'POL-001'),
  or keyword to search by topic (e.g. 'refund', 'cancel', 'electronics').
  """                                                                                                                                                            
  db = json.loads((DATA_DIR / "policies.json").read_text())
  if policy_id:                                                                                                                                                  
    policy = db["policies"].get(policy_id)
    return {"data": policy} if policy else {"error": f"Policy '{policy_id}' not found."}                                                                       
  if keyword: 
    matches = {pid: p for pid, p in db["policies"].items() if keyword.lower() in json.dumps(p).lower()}                                                                                                    
    return {"count": len(matches), "matches": matches}
  return {"error": "Provide either policy_id or keyword."}

billing_tool = FunctionTool(
  func=query_policies
)

billing_agent = LlmAgent(
  name="BillingAgent",
  model=GEMINI_MODEL,
  instruction="""
  You are a billing specialist that answers refund/charge issues using policy info or transaction data.
  You explain return, refund, shipping, cancellation, and warranty policies to customers,
  and confirm whether a refund or return is eligible.                                                                                                                                     
                                                                                                                                                              
  Always cite the Policy ID (e.g. POL-002) when explaining a policy.                                                                                                                                                                        
          
  Important rule: you may confirm refund eligibility up to $100.                                                                                             
  Flag anything above $100 as requiring supervisor approval.

  Use billing_tool to retrieve and explain company policies.
  """,
  description="Handles refund eligibility checks, return policy explanations, and cancellation requests.",
  output_key="statement_research",
  tools=[billing_tool]
)