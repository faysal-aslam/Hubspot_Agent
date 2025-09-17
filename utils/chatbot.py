import openai
import json
import os
from dotenv import load_dotenv

load_dotenv()

class ChatBot:
    def __init__(self):
        self.client = openai.OpenAI(api_key= "Enter API key")
    
    def extract_account_info(self, user_query):
        """
        Extract account information from user query using ChatGPT
        """
        prompt = f"""
        Extract account information from the following user query and return it as JSON.
        
        Required fields:
        - first_name: person's first name
        - last_name: person's last name  
        - email: email address
        - company: company name (if mentioned)
        - phone: phone number (if mentioned)
        
        User query: {user_query}
        
        Return only valid JSON with the extracted information. If information is missing, use null.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that extracts contact information from text and returns valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0
            )
            
            content = response.choices[0].message.content.strip()
            # Parse JSON response
            account_info = json.loads(content)
            
            return account_info
            
        except Exception as e:
            print(f"Error extracting account info: {e}")
            return None
    
    def validate_required_fields(self, account_info):
        """
        Check if required fields are present
        """
        required_fields = ['first_name', 'last_name', 'email']
        
        if not account_info:
            return False
            
        for field in required_fields:
            if not account_info.get(field):
                return False
                
        return True