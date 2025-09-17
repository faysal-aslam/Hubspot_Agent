import requests
import os
from dotenv import load_dotenv

load_dotenv()

class HubSpotClient:
    def __init__(self):
        self.api_key = "na2-feb4-8da1-4c2f-bc8c-e3188d1a96f9"
        self.base_url = "https://api.hubapi.com"
        
    def create_contact(self, account_info):
        """
        Create a contact in HubSpot CRM
        """
        url = f"{self.base_url}/crm/v3/objects/contacts"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Map account info to HubSpot contact properties
        properties = {
            "firstname": account_info.get("first_name"),
            "lastname": account_info.get("last_name"),
            "email": account_info.get("email")
        }
        
        # Add optional fields if available
        if account_info.get("company"):
            properties["company"] = account_info.get("company")
            
        if account_info.get("phone"):
            properties["phone"] = account_info.get("phone")
        
        data = {"properties": properties}
        
        try:
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code == 201:
                contact = response.json()
                print(f"Contact created successfully with ID: {contact['id']}")
                return contact
            else:
                print(f"Error creating contact: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Exception creating contact: {e}")
            return None
    
    def create_company(self, company_name, contact_id=None):
        """
        Create a company in HubSpot CRM and optionally associate with contact
        """
        if not company_name:
            return None
            
        url = f"{self.base_url}/crm/v3/objects/companies"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "properties": {
                "name": company_name
            }
        }
        
        try:
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code == 201:
                company = response.json()
                print(f"Company created successfully with ID: {company['id']}")
                
                # Associate with contact if provided
                if contact_id:
                    self.associate_contact_company(contact_id, company['id'])
                
                return company
            else:
                print(f"Error creating company: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Exception creating company: {e}")
            return None
    
    def associate_contact_company(self, contact_id, company_id):
        """
        Associate a contact with a company
        """
        url = f"{self.base_url}/crm/v4/objects/contacts/{contact_id}/associations/companies/{company_id}"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = [
            {
                "associationCategory": "HUBSPOT_DEFINED",
                "associationTypeId": 1  # Contact to Company association
            }
        ]
        
        try:
            response = requests.put(url, json=data, headers=headers)
            
            if response.status_code in [200, 201]:
                print("Contact and Company associated successfully")
                return True
            else:
                print(f"Error associating contact and company: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Exception associating contact and company: {e}")
            return False