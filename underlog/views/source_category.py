import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .views import server_names

# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")


def source_cat(request):
    # ---- SQL: fetch all logs ----
    query = text("""
        SELECT source
        FROM logs
    """)
    
    # ---- Load into pandas DataFrame ----
    with engine.connect() as conn:
        logs_df = pd.read_sql(query, conn)

    if logs_df.empty:
        context = {
            'top_sources': [],
            'sum_source_value': 0
        }
        return render(request, 'temp/source_cat.html', context)

    # ---- Count occurrences of each source ----
    source_counts = logs_df['source'].value_counts()
    sum_source_value = source_counts.sum()
    top_sources = source_counts.head(10)

    # ---- Create DataFrame for top sources ----
    top_sources_df = top_sources.reset_index()
    top_sources_df.columns = ['source', 'count']
    top_sources_df['description'] = top_sources_df['source'].map(server_names).fillna('Unknown')

    # ---- Sort by count descending ----
    top_sources_df = top_sources_df.sort_values(by='count', ascending=False)

    # ---- Pass data to template ----
    context = {
        'top_sources': top_sources_df.to_dict(orient='records'),
        'sum_source_value': sum_source_value
    }

    return render(request, 'temp/source_cat.html', context)
