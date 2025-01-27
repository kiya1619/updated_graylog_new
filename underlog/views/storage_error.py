from django.shortcuts import render 
import re
import pandas as pd
from urllib.parse import quote
from sqlalchemy import create_engine
from .views import disk_space_error
from django.contrib.auth.decorators import login_required


# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")

@login_required
def Diskspaceerror(request):
    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_sql(query, engine)    
    # Ensure timestamp is properly formatted
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce')
    if logs_df['timestamp'].isnull().any():
        logs_df = logs_df.dropna(subset=['timestamp'])
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)
    regex_pattern = '|'.join(map(re.escape, disk_space_error))

    space_error = logs_df[logs_df['message'].str.contains(regex_pattern, case=False, na=False)]
    sources = space_error['source'].unique()
    cnt = len(space_error) 
    

   
    

    # Render database error template
    context = {'space_error': space_error,
               'cnt':cnt,
               'sources':sources
        
       
               
               }
    return render(request, 'error_categories/space_error.html', context)