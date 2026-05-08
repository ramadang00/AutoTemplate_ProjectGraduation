import gspread
from oauth2client.service_account import ServiceAccountCredentials
import google.generativeai as genai
import datetime

# --- CONFIGURATION ---
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GOOGLE_SHEETS_JSON = "credentials.json" # Your service account file
SHEET_NAME = "Project_Orders"

# Setup Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

# Setup Google Sheets
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_JSON, scope)
client = gspread.authorize(creds)
sheet = client.open(SHEET_NAME).sheet1

def generate_project_content(name, p_type, team):
    """Triggers Gemini to create the project text."""
    prompt = f"""
    Generate a professional project plan.
    - Name: {name}
    - Type: {p_type}
    - Team: {team}
    
    Structure the response with clear headings: Executive Summary, Operations, Finance, and Marketing.
    """
    response = model.generate_content(prompt)
    return response.text

def log_to_sheet(name, p_type, team, content):
    """Logs the request and the generated result to Google Sheets."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Truncate content for the sheet if it's too long, or store a summary
    summary = content[:500] + "..." 
    
    row = [timestamp, name, p_type, team, summary, "400 EGP", "Pending"]
    sheet.append_row(row)
    print("Successfully logged to Google Sheets.")

# --- EXECUTION ---
if __name__ == "__main__":
    # Simulate data coming from WhatsApp
    user_name = "TechFlow Logistics"
    project_type = "Delivery Startup"
    team_members = "Ahmed, Sara, Omar"

    print("Generating project content...")
    generated_text = generate_project_content(user_name, project_type, team_members)
    
    print("Logging to Sheets...")
    log_to_sheet(user_name, project_type, team_members, generated_text)
    
    print("\n--- GENERATED PREVIEW ---")
    print(generated_text[:300]) # Preview of the AI output