from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools import FunctionTool
import json                                                                                                                                                        
from pathlib import Path                                                                                                                                           
                                                                                                                                                                     
DATA_DIR = Path(__file__).parent.parent.parent / "data"
GEMINI_MODEL = "gemini-2.5-flash"                                                                                                                                   
                                                                                                                                                                     
async def query_orders(order_id: str = None, keyword: str = None) -> dict:
  """                                                                                                                                                            
  Query the order database. Provide order_id to fetch a specific order,
  or keyword to search across all orders (by status, carrier, customer_id, etc.).                                                                                
  """                                                                                                                                                            
  db = json.loads((DATA_DIR / "orders.json").read_text())                                                                                                      
  if order_id:                                                                                                                                                   
    order = db["orders"].get(order_id)
    return {"data": order} if order else {"error": f"Order '{order_id}' not found."}                                                                           
  if keyword:                                                                                                                                                    
    matches = {oid: o for oid, o in db["orders"].items() if keyword.lower() in json.dumps(o).lower()}                                                                                                    
    return {"count": len(matches), "matches": matches}                                                                                                         
  return {"error": "Provide either order_id or keyword."}

orders_tool = FunctionTool(
  func=query_orders
)

order_agent = LlmAgent(
  name="OrderAgent",
  model=GEMINI_MODEL,
  instruction="""
  You are an order specialist that fetches order status, shipping queries, tracking info from order DB.
  You help customers check their order status, track shipments, understand delivery delays, and initiate returns or cancellations.                                                                        
                                                                                                                                                              
  Always ask for the order ID before querying.                                                                                 
                                                                                                                                                              
  Valid statuses: Processing | In Transit | Delayed | Delivered | Return Requested | Cancelled.                                                              
  Never promise a delivery date not confirmed by the carrier field.  

  Use orders_tool to look up or search customer orders.
  """,
  description="Handles customer inquiries about order status, shipping, tracking, and delivery.",
  output_key="statement_research",
  tools=[orders_tool]
)