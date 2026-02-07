from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from collections import Counter
from django.db import connection
import re

from .views import (
    database_error,
    network_error,
    authentication_error,
    configuration_error,
    disk_space_error,
    log_level_mapping
)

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
    return "Generallog"

# ===== Normalize Message =====
def normalize_message(message):
    message = re.sub(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z', '', message)
    message = re.sub(r'log_id=[\w\d]+', '', message)
    message = re.sub(r'/[\w/._]+', '', message)
    message = re.sub(r'\d+', '', message)
    return message.strip()

# ===== View =====
@login_required
def errorcategory(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    query = """
        SELECT message, level
        FROM logs
        WHERE 1=1
    """
    params = []

    if start_date:
        query += " AND DATE(timestamp) >= %s"
        params.append(start_date)

    if end_date:
        query += " AND DATE(timestamp) <= %s"
        params.append(end_date)

    query += " ORDER BY timestamp DESC"

    with connection.cursor() as cursor:
        cursor.execute(query, params)
        rows = cursor.fetchall()

    categories = []
    normalized_messages = []
    severity_levels = []
    original_map = {}

    for message, level in rows:
        category = categorize_error(message)
        categories.append(category)

        norm_msg = normalize_message(message)
        normalized_messages.append(norm_msg)

        if norm_msg not in original_map:
            original_map[norm_msg] = message

        level_str = log_level_mapping.get(str(level).strip(), "OTHER")
        severity_levels.append(level_str)

    category_counts = Counter(categories)
    normalized_counts = Counter(normalized_messages).most_common(10)
    severity_counts = Counter(severity_levels)

    top_error_messages = [
        {
            "original": original_map[norm],
            "normalized": norm,
            "count": count
        }
        for norm, count in normalized_counts
    ]

    context = {
        "start_date": start_date,
        "end_date": end_date,

        "database_error_count": category_counts.get("DatabaseError", 0),
        "network_error_count": category_counts.get("NetworkError", 0),
        "auth_count": category_counts.get("AuthenticationError", 0),
        "config_count": category_counts.get("ConfigurationError", 0),
        "space_error": category_counts.get("Diskspaceerror", 0),
        "general_count": category_counts.get("Generallog", 0),
        "total": sum(category_counts.values()),

        "critical_count_normalized": severity_counts.get("CRITICAL", 0),
        "error_count_normalized": severity_counts.get("ERROR", 0),
        "warning_count_normalized": severity_counts.get("WARNING", 0),
        "info_count_normalized": severity_counts.get("INFO", 0),

        "top_error_messages": top_error_messages,
    }

    return render(request, "temp/errorcategory.html", context)
