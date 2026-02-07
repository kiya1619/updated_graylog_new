from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db import connection

# 🔥 single source of truth
from .views import log_level_mapping


@login_required
def medium(request):
    """
    Show ONLY WARNING logs using log_level_mapping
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

    warning_logs = []
    sources = set()

    for timestamp, source, level, message in rows:
        # ✅ normalize level safely
        normalized_level = log_level_mapping.get(
            str(level).strip().lower(),
            "OTHER"
        )

        # ✅ FILTER ONLY WARNING
        if normalized_level == "WARNING":
            warning_logs.append({
                "timestamp": timestamp,
                "source": source or "Unknown",
                "level": normalized_level,
                "message": message,
            })
            sources.add(source or "Unknown")

    context = {
        "logs_df": warning_logs,
        "cnt": len(warning_logs),
        "sources": sorted(sources),
    }

    return render(request, "severity_category/warning.html", context)
