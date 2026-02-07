from sqlalchemy import create_engine
import pandas as pd
from urllib.parse import quote
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .views import log_level_mapping

# ===============================
# PostgreSQL Configuration
# ===============================
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")

engine = create_engine(
    f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}"
)

QUERY = """
SELECT
    timestamp,
    source,
    message,
    level
FROM logs
ORDER BY timestamp DESC
LIMIT 15000
"""



def criticall(request):
    # 🔹 Load logs from DB
    logs_df = pd.read_sql(QUERY, engine)

    # 🔹 Fix timestamp
    logs_df['timestamp'] = pd.to_datetime(
        logs_df['timestamp'],
        errors='coerce',
        utc=True
    )
    logs_df['timestamp'] = (
        logs_df['timestamp']
        .dt.tz_convert('Africa/Addis_Ababa')
        .dt.tz_localize(None)
    )

    # 🔹 Normalize log level using mapping
    def normalize_level(row):
        if pd.notna(row['level']):
            return log_level_mapping.get(
                str(row['level']).strip().lower(),
                "OTHER"
            )
        return "OTHER"

    logs_df['normalized'] = logs_df.apply(normalize_level, axis=1)

    # 🔥 FILTER ONLY CRITICAL
    logs_df = logs_df[logs_df['normalized'] == 'CRITICAL']

    # 🔹 Sort latest first
    logs_df = logs_df.sort_values(by='timestamp', ascending=False)

    context = {
        'logs_df': logs_df.to_dict(orient='records'),
        'cnt': len(logs_df),
        'sources': logs_df['source'].dropna().unique().tolist(),
    }

    return render(request, 'severity_category/criticall.html', context)
