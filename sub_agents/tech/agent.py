from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools import FunctionTool
import json                                                                                                                                                        
from pathlib import Path                                                                                                                                           
                                                                                                                                                                     
DATA_DIR = Path(__file__).parent.parent.parent / "data"
GEMINI_MODEL = "gemini-2.5-flash"                                                                                                                                                                                                                                
                                                                                                                                                                    
async def query_knowledge_base(kb_id: str = None, keyword: str = None, escalation_team: str = None) -> dict:                                                             
  """         
  Query the knowledge base. Provide kb_id to fetch a troubleshooting article (e.g. 'KB-003'),                                                                    
  keyword to search by symptom, or escalation_team to get contact and SLA (e.g. 'supervisor').
  """                                                                                                                                                            
  db = json.loads((DATA_DIR / "knowledge_base.json").read_text())
  kb = db["knowledge_base"]                                                                                                                                      
  if kb_id:   
    article = kb["troubleshooting"].get(kb_id)                                                                                                                 
    return {"data": article} if article else {"error": f"KB article '{kb_id}' not found."}
  if keyword:                                                                                                                                                    
    matches = {kid: a for kid, a in kb["troubleshooting"].items() if keyword.lower() in json.dumps(a).lower()}                                                                                                    
    return {"count": len(matches), "matches": matches}
  if escalation_team:                                                                                                                                            
    path = kb["escalation_paths"].get(escalation_team)
    return {"data": path} if path else {"error": f"Escalation team '{escalation_team}' not found."}                                                            
  return {"error": "Provide kb_id, keyword, or escalation_team."}    

knowledge_base_tool = FunctionTool(
  func=query_knowledge_base
)

tech_agent = LlmAgent(
  name="TechAgent",
  model=GEMINI_MODEL,
  instruction="""
  You are an elite technical support specialist that troubleshoots using a knowledge base of known issues.
  You help customers troubleshoot product issues, identify defect coverage under warranty,
  and route unresolved cases to the right team.

  Use knowledge_base_tool to find troubleshooting guides and escalation contacts.
  """,
  description="Handles product troubleshooting, defects, and escalation routing.",
  output_key="statement_research",
  tools=[knowledge_base_tool]
)