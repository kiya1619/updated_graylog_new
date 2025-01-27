from django.shortcuts import render
import pandas as pd
from urllib.parse import quote 
from sqlalchemy import create_engine
from .views import authentication_error
import re
from django.contrib.auth.decorators import login_required

# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")


@login_required
def auth(request):

    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_sql(query, engine)    
    # Ensure timestamp is properly formatted
    
    if logs_df['timestamp'].isnull().any():
        print("Invalid timestamps found. Dropping these rows.")
        logs_df = logs_df.dropna(subset=['timestamp'])
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)
    def categorize_error(message):
        message_lower = str(message).lower()  # Ensure the message is a string and convert it to lowercase
        if any(db_error.lower() in message_lower for db_error in authentication_error):
            return 'AuthenticationError'
        else:
            return None
    # Filter the logs where the 'message' column contains any of the database errors
    logs_df['error_type'] = logs_df['message'].apply(categorize_error)
    Auth_error_logs = logs_df[logs_df['error_type'] == 'AuthenticationError']

    sources = Auth_error_logs['source'].unique()
    cnt = len(Auth_error_logs)    

    # Render database error template
    context = {'Auth_error_logs': Auth_error_logs,
               'cnt':cnt,
               'sources':sources
       
               
               }
    return render(request, 'error_categories/auth.html', context)