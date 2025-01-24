from django.shortcuts import render
from sqlalchemy import create_engine
import pandas as pd
from urllib.parse import quote
from .views import nginx_error
import re
from django.contrib.auth.decorators import login_required





# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")

@login_required
def nginix_error(request):
    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_sql(query, engine)
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)
    if logs_df['timestamp'].isnull().any():
        print("Invalid timestamps found. Dropping these rows.")
        logs_df = logs_df.dropna(subset=['timestamp'])

   

    # Create a regular expression pattern that matches any of the database error messages
    regex_pattern = r'\b(?:' + '|'.join(map(re.escape, nginx_error)) + r')\b'

    # Filter the logs where the 'message' column contains any of the database errors
    nginix_error_logs = logs_df[logs_df['message'].str.contains(regex_pattern, case=False, na=False)]

    # Count the number of database error logs
    cnt = len(nginix_error_logs)

    # Apply the categorize_database_error function to each message in the 'message' column
 

    # Prepare the context for rendering
    context = {
        'nginix_error_logs': nginix_error_logs,
        'cnt': cnt
    }

    return render(request, 'error_categories/nginix_error.html', context)