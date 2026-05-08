from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import google.generativeai as genai
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import datetime

app = Flask(__name__)

# --- CONFIG ---
GEMINI_API_KEY = "YOUR_GEMINI_KEY"
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

# Google Sheets Setup
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Project_Orders").sheet1

@app.route("/whatsapp", methods=['POST'])
def whatsapp_reply():
    # 1. Get the message and phone number
    incoming_msg = request.values.get('Body', '').lower()
    sender_number = request.values.get('From', '')

    # 2. Logic: If user is starting a new project
    if "project" in incoming_msg:
        # Ask Gemini to summarize the user's intent or generate content
        response = model.generate_content(f"Create a 1-page business summary for: {incoming_msg}")
        generated_text = response.text
        
        # 3. Log to Google Sheets
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        sheet.append_row([timestamp, sender_number, incoming_msg, "400 EGP", "Pending"])
        
        # 4. Prepare WhatsApp Reply
        reply = MessagingResponse()
        reply.message(f"✅ Order Received! Here is your draft:\n\n{generated_text[:500]}...\n\nPlease pay 400 EGP to [Vodafone Cash Number] to receive the full PDF.")
        return str(reply)

    else:
        # Standard Greeting
        reply = MessagingResponse()
        reply.message("Welcome to Captain Project! 🚀\nTo start, reply with: 'Project [Name] for [Type]'")
        return str(reply)

if __name__ == "__main__":
    app.run(port=5000)