from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote
import re
from .views import network_error

# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")

engine = create_engine(
    f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}"
)

def network(request):
    # ---- SQL QUERY: fetch all logs ----
    query = text("""
        SELECT timestamp, source, message
        FROM logs
        ORDER BY timestamp DESC
    """)

    with engine.connect() as conn:
        logs_df = pd.read_sql(query, conn)

    if logs_df.empty:
        context = {
            'network_error_logs': [],
            'network_error_logs_oriented': [],
            'cnt': 0,
            'sources': []
        }
        return render(request, 'error_categories/network.html', context)

    # ---- TIMESTAMP CLEANING ----
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df = logs_df.dropna(subset=['timestamp'])
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)

    # ---- ERROR CATEGORIZATION USING REGEX ----
    pattern = re.compile('|'.join(re.escape(err) for err in network_error), flags=re.IGNORECASE)

    def categorize_error(message):
        if not isinstance(message, str):
            return None
        return 'NetworkError' if pattern.search(message) else None

    logs_df['error_type'] = logs_df['message'].apply(categorize_error)

    # ---- FILTER NETWORK ERRORS ----
    network_error_logs = logs_df[logs_df['error_type'] == 'NetworkError']
    network_error_logs_oriented = network_error_logs.to_dict(orient='records')
    sources = network_error_logs['source'].unique()
    cnt = len(network_error_logs)

    context = {
        'network_error_logs': network_error_logs,
        'network_error_logs_oriented': network_error_logs_oriented,
        'cnt': cnt,
        'sources': sources
    }

    return render(request, 'error_categories/network.html', context)
