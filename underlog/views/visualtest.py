import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote
from django.shortcuts import render
from collections import Counter, defaultdict
from .views import log_level_mapping
from .views import (
    database_error,
    network_error,
    authentication_error,
    configuration_error,
    disk_space_error
)
import re
import json  # <-- important

# ===== Normalize Keywords =====
database_error_kw = {k.lower() for k in database_error}
network_error_kw = {k.lower() for k in network_error}
authentication_error_kw = {k.lower() for k in authentication_error}
configuration_error_kw = {k.lower() for k in configuration_error}
disk_space_error_kw = {k.lower() for k in disk_space_error}

# ===== Categorize Error =====
def categorize_error(message):
    msg = str(message).lower()
    if any(k in msg for k in disk_space_error_kw):
        return "Diskspaceerror"
    if any(k in msg for k in database_error_kw):
        return "DatabaseError"
    if any(k in msg for k in authentication_error_kw):
        return "AuthenticationError"
    if any(k in msg for k in network_error_kw):
        return "NetworkError"
    if any(k in msg for k in configuration_error_kw):
        return "ConfigurationError"

# ===== Normalize Message for top messages =====
def normalize_message(message):
    message = re.sub(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z', '', message)
    message = re.sub(r'log_id=[\w\d]+', '', message)
    message = re.sub(r'/[\w/._]+', '', message)
    message = re.sub(r'\d+', '', message)
    return message.strip()

# ===== Dashboard View =====
def log_dashboard(request):
    db_host = "localhost"
    db_name = "graylog"
    db_user = "postgres"
    db_password = quote("admin@123")
    engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")

    query = "SELECT message, source, level, timestamp FROM logs"
    df = pd.read_sql(query, engine)

    df["level"] = df["level"].astype(str).str.strip()
    df["level_str"] = df["level"].map(log_level_mapping).fillna("OTHER")
    df["category"] = df["message"].apply(categorize_error)
    df["normalized_msg"] = df["message"].apply(normalize_message)
    df["date"] = pd.to_datetime(df["timestamp"]).dt.date

    # ------------------ Severity Counts ------------------
    severity_labels = ["CRITICAL", "ERROR", "WARNING", "INFO"]
    severity_counts = Counter(df["level_str"])
    severity_values = [severity_counts.get(label, 0) for label in severity_labels]

    # ------------------ Category Counts ------------------
    all_categories = ["DatabaseError", "NetworkError", "AuthenticationError",
                      "ConfigurationError", "Diskspaceerror", "Generallog"]
    category_counts = Counter(df["category"])
    category_values = [category_counts.get(cat, 0) for cat in all_categories]

    # ------------------ Top Sources ------------------
    source_counts = df["source"].fillna("Unknown").value_counts().head(10)
    source_labels = source_counts.index.tolist()
    source_values = source_counts.values.tolist()

    # ------------------ Top Messages ------------------
    top_messages_counts = df["normalized_msg"].value_counts().head(10)
    top_messages_labels = top_messages_counts.index.tolist()
    top_messages_values = top_messages_counts.values.tolist()

    # ------------------ Logs Over Time ------------------
    time_labels = sorted(df["date"].unique())
    logs_over_time = {label: [] for label in severity_labels}
    for date in time_labels:
        day_df = df[df["date"] == date]
        for label in severity_labels:
            logs_over_time[label].append(len(day_df[day_df["level_str"] == label]))

    # ------------------ Pass JSON-safe objects ------------------
    context = {
    "total_logs": len(df),
    "critical_count": severity_counts.get("CRITICAL", 0),
    "error_count": severity_counts.get("ERROR", 0),
    "warning_count": severity_counts.get("WARNING", 0),
    "info_count": severity_counts.get("INFO", 0),
    
    # For charts
    "severity_labels": json.dumps(severity_labels),
    "severity_values": json.dumps(severity_values),
    "category_labels": json.dumps(all_categories),
    "category_values": json.dumps(category_values),
    "source_labels": json.dumps(source_labels),
    "source_values": json.dumps(source_values),
    "top_messages_labels": json.dumps(top_messages_labels),
    "top_messages_values": json.dumps(top_messages_values),
    "time_labels": json.dumps([str(d) for d in time_labels]),
    "time_values_by_level": json.dumps(logs_over_time),
}

    return render(request, "temp/dashboardtest.html", context)
