from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from sqlalchemy import create_engine, text
from urllib.parse import quote
from datetime import datetime, timedelta, timezone
import re
from .views import disk_space_error  # your keyword set
import pandas as pd

# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")

engine = create_engine(
    f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}"
)


def Diskspaceerror(request):
    query = text("""
        SELECT timestamp, source, message
        FROM logs
        ORDER BY timestamp DESC
    """)
    with engine.connect() as conn:
        logs_df = pd.read_sql(query, conn)
    # ---- SAFETY CHECK ----
    if logs_df.empty:
        context = {
            'space_error': [],
            'cnt': 0,
            'sources': []
        }
        return render(request, 'error_categories/space_error.html', context)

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

    # ---- DISK SPACE ERROR CATEGORIZATION ----
    # Precompile regex pattern
    pattern = re.compile(
        '|'.join(re.escape(err.lower()) for err in disk_space_error),
        flags=re.IGNORECASE
    )

    def is_disk_space_error(message):
        if not isinstance(message, str):
            return False
        return bool(pattern.search(message))

    logs_df['error_type'] = logs_df['message'].apply(is_disk_space_error)

    space_error = logs_df[logs_df['error_type'] == True]

    # ---- DATA FOR TEMPLATE ----
    sources = space_error['source'].unique()
    cnt = len(space_error)

    context = {
        'space_error': space_error,
        'cnt': cnt,
        'sources': sources
    }

    return render(request, 'error_categories/space_error.html', context)
