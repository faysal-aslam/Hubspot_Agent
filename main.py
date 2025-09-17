from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Optional
from utils.chatbot import ChatBot
from utils.hubspot import HubSpotClient
from utils.email import EmailSender

# ===== CONFIGURATION =====
# Set to True to bypass HubSpot and only send confirmation email
# Set to False to use full HubSpot integration (requires paid API key)
BYPASS_HUBSPOT = True

# Define the state structure
class WorkflowState(TypedDict):
    user_query: str
    account_info: Optional[dict]
    hubspot_contact: Optional[dict]
    hubspot_company: Optional[dict]
    email_sent: bool
    error_message: Optional[str]
    status: str

class CRMWorkflow:
    def __init__(self, bypass_hubspot=False):
        self.chatbot = ChatBot()
        self.hubspot = HubSpotClient()
        self.email_sender = EmailSender()
        self.bypass_hubspot = bypass_hubspot
        
    def extract_account_info_node(self, state: WorkflowState) -> WorkflowState:
        """
        Node 1: Extract account information from user query using ChatGPT
        """
        print("Step 1: Extracting account information from user query...")
        
        try:
            account_info = self.chatbot.extract_account_info(state["user_query"])
            
            if not account_info or not self.chatbot.validate_required_fields(account_info):
                return {
                    **state,
                    "error_message": "Could not extract required account information (first_name, last_name, email)",
                    "status": "failed"
                }
            
            print(f"✓ Account info extracted: {account_info['first_name']} {account_info['last_name']} ({account_info['email']})")
            
            return {
                **state,
                "account_info": account_info,
                "status": "info_extracted"
            }
            
        except Exception as e:
            return {
                **state,
                "error_message": f"Error extracting account info: {str(e)}",
                "status": "failed"
            }
    
    def bypass_hubspot_node(self, state: WorkflowState) -> WorkflowState:
        """
        Node 2 (Bypass): Skip HubSpot and go directly to email
        """
        print("Step 2: Bypassing HubSpot (bypass mode enabled)...")
        
        # Create a mock contact structure for email consistency
        mock_contact = {
            "id": "BYPASSED",
            "properties": {
                "firstname": state["account_info"]["first_name"],
                "lastname": state["account_info"]["last_name"],
                "email": state["account_info"]["email"]
            }
        }
        
        print("✓ HubSpot bypassed - proceeding directly to email confirmation")
        
        return {
            **state,
            "hubspot_contact": mock_contact,
            "hubspot_company": None,
            "status": "hubspot_bypassed"
        }
    
    def create_hubspot_contact_node(self, state: WorkflowState) -> WorkflowState:
        """
        Node 2: Create contact in HubSpot CRM
        """
        print("Step 2: Creating contact in HubSpot CRM...")
        
        try:
            hubspot_contact = self.hubspot.create_contact(state["account_info"])
            
            if not hubspot_contact:
                return {
                    **state,
                    "error_message": "Failed to create contact in HubSpot",
                    "status": "failed"
                }
            
            # Create company if mentioned
            hubspot_company = None
            if state["account_info"].get("company"):
                print("Step 2b: Creating company in HubSpot...")
                hubspot_company = self.hubspot.create_company(
                    state["account_info"]["company"], 
                    hubspot_contact["id"]
                )
            
            print(f"✓ HubSpot contact created with ID: {hubspot_contact['id']}")
            
            return {
                **state,
                "hubspot_contact": hubspot_contact,
                "hubspot_company": hubspot_company,
                "status": "hubspot_created"
            }
            
        except Exception as e:
            return {
                **state,
                "error_message": f"Error creating HubSpot contact: {str(e)}",
                "status": "failed"
            }
    
    def send_confirmation_email_node(self, state: WorkflowState) -> WorkflowState:
        """
        Node 3: Send confirmation email to client
        """
        print("Step 3: Sending confirmation email...")
        
        try:
            # Get contact ID (could be real HubSpot ID or "BYPASSED")
            contact_id = state["hubspot_contact"]["id"] if state["hubspot_contact"] else None
            
            email_sent = self.email_sender.send_confirmation_email(
                recipient_email=state["account_info"]["email"],
                account_info=state["account_info"],
                hubspot_contact_id=contact_id
            )
            
            if email_sent:
                print("✓ Confirmation email sent successfully!")
                status = "completed"
            else:
                if self.bypass_hubspot:
                    print("❌ Error: Email could not be sent")
                    status = "failed"
                else:
                    print("⚠ Warning: Email could not be sent, but contact was created in HubSpot")
                    status = "partial_success"
            
            return {
                **state,
                "email_sent": email_sent,
                "status": status
            }
            
        except Exception as e:
            error_status = "failed" if self.bypass_hubspot else "partial_success"
            return {
                **state,
                "email_sent": False,
                "error_message": f"Error sending email: {str(e)}",
                "status": error_status
            }
    
    def should_continue(self, state: WorkflowState) -> str:
        """
        Conditional edge to determine next step
        """
        status = state.get("status", "")
        
        if status == "failed":
            return END
        elif status == "info_extracted":
            # Choose path based on bypass setting
            if self.bypass_hubspot:
                return "bypass_hubspot"
            else:
                return "create_hubspot_contact"
        elif status in ["hubspot_created", "hubspot_bypassed"]:
            return "send_confirmation_email"
        else:
            return END
    
    def create_workflow(self):
        """
        Create and compile the LangGraph workflow
        """
        workflow = StateGraph(WorkflowState)
        
        # Add nodes
        workflow.add_node("extract_account_info", self.extract_account_info_node)
        workflow.add_node("bypass_hubspot", self.bypass_hubspot_node)
        workflow.add_node("create_hubspot_contact", self.create_hubspot_contact_node)
        workflow.add_node("send_confirmation_email", self.send_confirmation_email_node)
        
        # Add edges
        workflow.add_edge(START, "extract_account_info")
        workflow.add_conditional_edges("extract_account_info", self.should_continue)
        workflow.add_conditional_edges("create_hubspot_contact", self.should_continue)
        workflow.add_edge("bypass_hubspot", "send_confirmation_email")
        workflow.add_edge("send_confirmation_email", END)
        
        return workflow.compile()

def main():
    """
    Main function to run the CRM workflow
    """
    print("=== CRM Account Creation System ===")
    print(f"Mode: {'EMAIL ONLY (HubSpot Bypassed)' if BYPASS_HUBSPOT else 'FULL CRM + EMAIL'}")
    print()
    
    # Get user input
    user_query = input("Enter account information: ")
    
    if not user_query.strip():
        print("Error: Please provide account information")
        return
    
    # Initialize workflow
    crm_workflow = CRMWorkflow(bypass_hubspot=BYPASS_HUBSPOT)
    app = crm_workflow.create_workflow()
    
    # Initial state
    initial_state = {
        "user_query": user_query,
        "account_info": None,
        "hubspot_contact": None,
        "hubspot_company": None,
        "email_sent": False,
        "error_message": None,
        "status": "started"
    }
    
    print(f"Processing: {user_query}\n")
    
    # Run the workflow
    try:
        final_state = app.invoke(initial_state)
        
        # Print results
        print("\n" + "="*50)
        print("WORKFLOW RESULTS:")
        print("="*50)
        
        if final_state["status"] == "completed":
            if BYPASS_HUBSPOT:
                print("✅ SUCCESS: Account information extracted and confirmation email sent!")
                print(f"   Email sent to: {final_state['account_info']['email']}")
            else:
                print("✅ SUCCESS: Account created and confirmation email sent!")
                print(f"   Contact ID: {final_state['hubspot_contact']['id']}")
                print(f"   Email: {final_state['account_info']['email']}")
            
        elif final_state["status"] == "partial_success":
            print("⚠️  PARTIAL SUCCESS: Account created but email failed")
            print(f"   Contact ID: {final_state['hubspot_contact']['id']}")
            print(f"   Error: {final_state.get('error_message', 'Unknown email error')}")
            
        elif final_state["status"] == "failed":
            print("❌ FAILED:")
            print(f"   Error: {final_state.get('error_message', 'Unknown error')}")
            
        else:
            print(f"Status: {final_state['status']}")
            
    except Exception as e:
        print(f"❌ WORKFLOW ERROR: {str(e)}")

if __name__ == "__main__":
    main()