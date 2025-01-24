import pandas as pd
from django.shortcuts import redirect, render
from sqlalchemy import create_engine
from urllib.parse import quote
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import login_required
from .views import severity_keywords
from .views import log_level_mapping
# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")


query = "SELECT timestamp, source, message,winlogbeat_log_level,level FROM logs"
logs_df = pd.read_sql(query, engine)

logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)

@login_required
def criticall(request):
    logs_df = pd.read_sql(query, engine)

    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)


    def normalize_level(row):
    # Check if 'winlogbeat_log_level' exists and is not null
        if pd.notna(row['winlogbeat_log_level']):
            # Convert the value to a string for consistent mapping
            winlog_level = str(row['winlogbeat_log_level'])
            return log_level_mapping.get(winlog_level, "INFO")

        # Check if 'level' exists and is not null
        elif pd.notna(row['level']):
            # Convert the value to a string for consistent mapping
            level = str(row['level'])
            return log_level_mapping.get(level, "INFO")

    logs_df['normalized'] = logs_df.apply(normalize_level, axis=1)
    logs_df = logs_df[logs_df['normalized'] == 'CRITICAL']
    sources = logs_df['source'].unique()

    logs_df = logs_df.to_dict(orient='records')
    cnt = len(logs_df)

    context = {
        'logs_df' : logs_df,
        'cnt':cnt,
        'sources':sources
       
    }

    
    
    return render(request, 'severity_category/criticall.html', context)