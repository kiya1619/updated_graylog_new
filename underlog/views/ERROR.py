from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db import connection

# 🔥 import YOUR mapping (single source of truth)
from .views import log_level_mapping



def high(request):
    """
    Show ONLY ERROR logs using log_level_mapping
    """

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                timestamp,
                source,
                level,
                message
            FROM logs
            ORDER BY timestamp DESC
            LIMIT 15000
        """)
        rows = cursor.fetchall()

    error_logs = []
    sources = set()

    for timestamp, source, level, message in rows:
        # ✅ normalize level safely
        normalized_level = log_level_mapping.get(
            str(level).strip().lower(),
            "OTHER"
        )

        # ✅ FILTER ONLY ERROR
        if normalized_level == "ERROR":
            error_logs.append({
                "timestamp": timestamp,
                "source": source or "Unknown",
                "level": normalized_level,
                "message": message,
            })
            sources.add(source or "Unknown")

    context = {
        "logs_df": error_logs,
        "cnt": len(error_logs),
        "sources": sorted(sources),
    }

    return render(request, "severity_category/error.html", context)
