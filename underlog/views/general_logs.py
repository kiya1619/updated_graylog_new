from django.shortcuts import render
from sqlalchemy import create_engine
import re
from urllib.parse import quote
from .views import network_error, database_error, authentication_error, configuration_error
import pandas as pd
from django.contrib.auth.decorators import login_required
# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")



def general(request):
    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_csv("C:\\Users\\user\\Desktop\\updated_graylog\\underlog\\static\\logs\\processed_logs11111.csv")
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)
    def categorize_error(message):
        message_lower = message.lower()
        """Function to categorize error messages based on keywords."""
        if any(db_error.lower() in message_lower for db_error in network_error):
            return 'NetworkError'
        elif any(db_error.lower() in message_lower for db_error in authentication_error):
            return 'AuthenticationError'
        elif any(db_error.lower() in message_lower for db_error in database_error):
            return 'DatabaseError'
        elif any(db_error.lower() in message_lower for db_error in configuration_error):
            return 'ConfigurationError'
        else:
            return 'GeneralError'''
       
    

    # Filter general errors (errors that are not network, authentication, or database-related)
    logs_df['message'] = logs_df['message'].fillna('').astype(str)
    
    general_error_logs = logs_df[logs_df['message'].apply(lambda msg: categorize_error(msg) == 'GeneralError')]
    general_error_logs['formatted_timestamp'] = general_error_logs['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')

    
    cnt = len(general_error_logs)

    context = {'general_error_logs': general_error_logs,
               'cnt' : cnt
               
               
               }
    return render(request, 'error_categories/general.html', context)