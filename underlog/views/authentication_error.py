from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote
from datetime import datetime, timedelta, timezone

from .views import authentication_error


# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")

engine = create_engine(
    f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}"
)



def auth(request):
 
    # ---- SQL QUERY ----
    query = text("""
        SELECT timestamp, source, message
        FROM logs
        ORDER BY timestamp DESC
    """)

    # ---- LOAD DATA FROM DATABASE ----
    with engine.connect() as conn:
        logs_df = pd.read_sql(query, conn)

    # ---- HANDLE EMPTY RESULT ----
    if logs_df.empty:
        context = {
            'Auth_error_logs': [],
            'cnt': 0,
            'sources': []
        }
        return render(request, 'error_categories/auth.html', context)

    # ---- TIMESTAMP CLEANING ----
    logs_df['timestamp'] = pd.to_datetime(
        logs_df['timestamp'], errors='coerce', utc=True
    )

    logs_df = logs_df.dropna(subset=['timestamp'])

    logs_df['timestamp'] = (
        logs_df['timestamp']
        .dt.tz_convert('Africa/Addis_Ababa')
        .dt.tz_localize(None)
    )

    # ---- AUTHENTICATION ERROR CATEGORIZATION ----
    def categorize_error(message):
        message_lower = str(message).lower()
        if any(err.lower() in message_lower for err in authentication_error):
            return 'AuthenticationError'
        return None

    logs_df['error_type'] = logs_df['message'].apply(categorize_error)

    # ---- FILTER AUTH ERRORS ----
    Auth_error_logs = logs_df[
        logs_df['error_type'] == 'AuthenticationError'
    ]

    sources = Auth_error_logs['source'].unique()
    cnt = len(Auth_error_logs)

    # ---- CONTEXT ----
    context = {
        'Auth_error_logs': Auth_error_logs,
        'cnt': cnt,
        'sources': sources
    }

    return render(request, 'error_categories/auth.html', context)
