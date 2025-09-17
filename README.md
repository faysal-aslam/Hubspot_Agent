# Simple LangGraph CRM System

A simple LangGraph-based system that:
1. Extracts account information from user queries using ChatGPT
2. Creates contacts in HubSpot CRM
3. Sends confirmation emails to clients

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   - Copy `.env.example` to `.env`
   - Fill in your API keys and email credentials:
     - `OPENAI_API_KEY`: Your OpenAI API key
     - `HUBSPOT_API_KEY`: Your HubSpot private app token
     - `EMAIL_ADDRESS`: Your email address (Gmail recommended)
     - `EMAIL_PASSWORD`: Your app password (for Gmail)

3. **Run the system:**
   ```bash
   python main.py
   ```

## Usage

Run the system and enter account information like:
- "Create account for John Doe, email john@example.com, works at Acme Corp, phone 555-1234"
- "Add Jane Smith jane.smith@company.com from TechCorp to the system"

## Project Structure

```
├── main.py                 # LangGraph orchestrator
├── utils/
│   ├── chatbot.py         # ChatGPT integration
│   ├── hubspot.py         # HubSpot CRM integration
│   └── email.py           # Email sending functionality
├── requirements.txt       # Dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## API Keys Setup

### OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Create a new secret key
3. Add to `.env` file

### HubSpot API Key
1. Go to HubSpot Developer Account
2. Create a private app
3. Enable required scopes (contacts, companies)
4. Copy the access token

### Gmail App Password
1. Enable 2-factor authentication
2. Generate an app password
3. Use the app password (not your regular password)