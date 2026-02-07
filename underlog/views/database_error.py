from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from sqlalchemy import create_engine, text
from urllib.parse import quote
from datetime import datetime, timedelta, timezone
import re
from .views import database_error  # your keyword set

import pandas as pd
# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")

engine = create_engine(
    f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}"
)


def database(request):

    # ---- SQL QUERY ----
    query = text("""
        SELECT timestamp, source, message
        FROM logs
        ORDER BY timestamp DESC
    """)

    # ---- LOAD DATA FROM DATABASE ----
    with engine.connect() as conn:
        logs_df = pd.read_sql(query, conn)

    # ---- SAFETY CHECK ----
    if logs_df.empty:
        context = {
            'database_error_logs': [],
            'cnt': 0,
            'sources': []
        }
        return render(request, 'error_categories/database.html', context)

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

    # ---- DATABASE ERROR CATEGORIZATION ----
    # Precompile regex pattern (lowercase)
    pattern = re.compile(
        '|'.join(re.escape(err.lower()) for err in database_error),
        flags=re.IGNORECASE
    )

    # Filter logs that match any database error keyword
    def is_database_error(message):
        if not isinstance(message, str):
            return False
        return bool(pattern.search(message))

    logs_df['error_type'] = logs_df['message'].apply(is_database_error)

    database_error_logs = logs_df[logs_df['error_type'] == True]

    # ---- DATA FOR TEMPLATE ----
    sources = database_error_logs['source'].unique()
    cnt = len(database_error_logs)

    context = {
        'database_error_logs': database_error_logs,
        'cnt': cnt,
        'sources': sources
    }

    return render(request, 'error_categories/database.html', context)
