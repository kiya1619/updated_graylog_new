import requests
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote
from datetime import datetime, timedelta, timezone
import pytz

# ===============================
# Graylog Config
# ===============================
GRAYLOG_URL = "http://10.10.101.116:9000/api/search/universal/relative"
GRAYLOG_USER = "admin"
GRAYLOG_PASS = "Admin@123"  # use API token in production

# ===============================
# PostgreSQL Config
# ===============================
DB_HOST = "localhost"
DB_NAME = "graylog"
DB_USER = "postgres"
DB_PASS = quote("admin@123")

# ===============================
# Time range for query
# ===============================
now = datetime.now(timezone.utc)
thirty_minutes_ago = now - timedelta(minutes=30)

params = {
    "query": "*",
    "from": thirty_minutes_ago.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    "to": now.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    "limit": 5000,
    "fields": "timestamp,source,level,message,_id"
}
headers = {
    "Accept": "application/json"
}

# ===============================
# Fetch logs from Graylog
# ===============================
response = requests.get(
    GRAYLOG_URL,
    params=params,
    auth=(GRAYLOG_USER, GRAYLOG_PASS),
    headers=headers
)

if response.status_code != 200:
    raise Exception(f"Graylog API error {response.status_code}: {response.text}")

data = response.json()
messages = data.get("messages", [])

if not messages:
    print("No messages found in Graylog response.")
    exit()

# ===============================
# Build DataFrame
# ===============================
rows = []
for item in messages:
    msg = item.get("message", {})
    rows.append({
        "graylog_id": msg.get("_id") or item.get("id"),  # fallback
        "timestamp": msg.get("timestamp"),
        "source": msg.get("source"),
        "level": msg.get("level"),
        "message": msg.get("message")
    })

logs_df = pd.DataFrame(rows)

# Convert timestamp to datetime and 24-hour format
logs_df["timestamp"] = pd.to_datetime(logs_df["timestamp"], errors="coerce", utc=True)
tz = pytz.timezone("Africa/Addis_Ababa")
logs_df["timestamp"] = logs_df["timestamp"].dt.tz_convert(tz).dt.tz_localize(None)

# ===============================
# Insert into PostgreSQL
# ===============================
engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}")

with engine.begin() as conn:
    logs_df.to_sql(
        "logs",
        conn,
        if_exists="append",
        index=False,
        method="multi",
        chunksize=2000
    )


print(f"Deleted old logs and inserted {len(logs_df)} new logs into PostgreSQL.")
