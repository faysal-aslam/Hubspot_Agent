import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

class EmailSender:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.email = os.getenv("EMAIL_ADDRESS")
        self.password = os.getenv("EMAIL_PASSWORD")
        
        # Check if email credentials are configured
        self.is_configured = bool(self.email and self.password)
        
    def send_confirmation_email(self, recipient_email, account_info, hubspot_contact_id=None):
        """
        Send confirmation email to the client
        """
        # If email not configured, use mock mode
        if not self.is_configured:
            return self._send_mock_email(recipient_email, account_info, hubspot_contact_id)
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = recipient_email
            msg['Subject'] = "Account Information Confirmation"
            
            # Create email body
            body = self.create_email_body(account_info, hubspot_contact_id)
            msg.attach(MIMEText(body, 'html'))
            
            # Connect to server and send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)
            
            text = msg.as_string()
            server.sendmail(self.email, recipient_email, text)
            server.quit()
            
            print(f"✓ Confirmation email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def _send_mock_email(self, recipient_email, account_info, hubspot_contact_id=None):
        """
        Mock email sending when credentials are not configured
        """
        print("\n" + "="*60)
        print("EMAIL MOCK MODE (No email credentials configured)")
        print("="*60)
        print(f"TO: {recipient_email}")
        print(f"FROM: [Your Email Here]")
        print(f"SUBJECT: Account Information Confirmation")
        print()
        print("EMAIL CONTENT:")
        print("-" * 40)
        
        # Create and display the email body as text
        first_name = account_info.get("first_name", "")
        last_name = account_info.get("last_name", "")
        company = account_info.get("company", "N/A")
        phone = account_info.get("phone", "N/A")
        
        print(f"Dear {first_name} {last_name},")
        print()
        print("Your account information has been successfully processed.")
        print()
        print("Details:")
        print(f"  * Name: {first_name} {last_name}")
        print(f"  * Email: {account_info.get('email')}")
        print(f"  * Company: {company}")
        print(f"  * Phone: {phone}")
        
        if hubspot_contact_id and hubspot_contact_id != "BYPASSED":
            print(f"  * HubSpot Contact ID: {hubspot_contact_id}")
        
        print()
        print("Thank you for your interest! We have received your information")
        print("and will be in touch soon.")
        print()
        print("Best regards,")
        print("The Team")
        print("="*60)
        print("Mock email displayed successfully!")
        
        return True
    
    def create_email_body(self, account_info, hubspot_contact_id=None):
        """
        Create HTML email body with account information
        """
        first_name = account_info.get("first_name", "")
        last_name = account_info.get("last_name", "")
        company = account_info.get("company", "N/A")
        phone = account_info.get("phone", "N/A")
        
        # Determine if this is bypass mode
        is_bypass_mode = hubspot_contact_id == "BYPASSED"
        
        html_body = f"""
        <html>
        <head></head>
        <body>
            <h2>Welcome to Our System!</h2>
            <p>Dear {first_name} {last_name},</p>
            
            <p>Your account information has been successfully processed. Here are your details:</p>
            
            <table border="1" cellpadding="10" cellspacing="0" style="border-collapse: collapse;">
                <tr>
                    <td><strong>Name:</strong></td>
                    <td>{first_name} {last_name}</td>
                </tr>
                <tr>
                    <td><strong>Email:</strong></td>
                    <td>{account_info.get("email")}</td>
                </tr>
                <tr>
                    <td><strong>Company:</strong></td>
                    <td>{company}</td>
                </tr>
                <tr>
                    <td><strong>Phone:</strong></td>
                    <td>{phone}</td>
                </tr>
        """
        
        if hubspot_contact_id and not is_bypass_mode:
            html_body += f"""
                <tr>
                    <td><strong>HubSpot Contact ID:</strong></td>
                    <td>{hubspot_contact_id}</td>
                </tr>
            """
        
        html_body += """
            </table>
            
            <p>Thank you for your interest! We have received your information and will be in touch soon.</p>
            
            <p>Best regards,<br>
            The Team</p>
        </body>
        </html>
        """
        
        return html_body