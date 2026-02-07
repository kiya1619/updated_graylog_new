from datetime import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db import connection

# ✅ Import the shared log_level_mapping from your main views
from .views import log_level_mapping


@login_required
def logs(request):
    """
    Display logs table with filters: source, date range, log_level
    Levels are normalized using log_level_mapping
    """
    search_source = request.GET.get("source")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    search_log_level = request.GET.get("log_level")

    # 1️⃣ Build SQL
    sql = "SELECT timestamp, source, level, message FROM logs WHERE 1=1"
    params = []

    if search_source:
        sql += " AND source = %s"
        params.append(search_source)

    if start_date:
        sql += " AND timestamp >= %s"
        params.append(f"{start_date} 00:00:00")

    if end_date:
        sql += " AND timestamp <= %s"
        params.append(f"{end_date} 23:59:59")

    sql += " ORDER BY timestamp DESC"

    # 2️⃣ Fetch data from DB
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        rows = cursor.fetchall()

    # 3️⃣ Normalize log levels using imported mapping
    logs_list = []
    for timestamp, source, level, message in rows:
        normalized_level = log_level_mapping.get(str(level).strip(), "OTHER")

        # Filter by selected log_level if provided
        if search_log_level and normalized_level != search_log_level.upper():
            continue

        logs_list.append({
            "timestamp": timestamp.strftime("%b %d, %Y, %I:%M:%S %p") if isinstance(timestamp, datetime) else timestamp,
            "source": source or "Unknown",
            "normalized_level": normalized_level,
            "message": message
        })

    # 4️⃣ Get distinct sources for filter dropdown
    with connection.cursor() as cursor:
        cursor.execute("SELECT DISTINCT source FROM logs ORDER BY source")
        sources_list = [row[0] for row in cursor.fetchall()]

    # 5️⃣ Prepare context
    context = {
        "logs_list": logs_list,
        "cnt": len(logs_list),
        "sources_list": sources_list,
        "search_source": search_source or "",
        "search_log_level": search_log_level or "",
        "start_date": start_date or "",
        "end_date": end_date or "",
    }

    return render(request, "temp/logtable.html", context)
