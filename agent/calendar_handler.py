from googleapiclient.discovery import build
from google.oauth2 import service_account
import os

def get_calendar_service():
    scopes = ['https://www.googleapis.com/auth/calendar']
    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    if not creds_path or not os.path.exists(creds_path):
        print("Google Credentials not found.")
        return None
        
    creds = service_account.Credentials.from_service_account_file(
        creds_path, scopes=scopes)
    service = build('calendar', 'v3', credentials=creds)
    return service

def schedule_meeting(summary, start_time, end_time, attendee_email):
    service = get_calendar_service()
    if not service:
        return None
        
    event = {
        'summary': summary,
        'start': {'dateTime': start_time},
        'end': {'dateTime': end_time},
        'attendees': [{'email': attendee_email}],
    }
    
    event = service.events().insert(calendarId='primary', body=event).execute()
    return event
