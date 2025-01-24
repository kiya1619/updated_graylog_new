import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote
from django.shortcuts import render, redirect
from .views import server_names
from django.contrib.auth.decorators import login_required

# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")


@login_required
def source_cat(request):
    query = "SELECT timestamp, source, message, level, winlogbeat_log_level FROM logs"
    logs_df = pd.read_sql(query, engine)

    # Count occurrences of each source
    source_counts = logs_df['source'].value_counts()
    sum_source_value = source_counts.sum()
    top_sources = source_counts.head(10)

    # Map source names to descriptions
    

    # Create a DataFrame with mapped names for better visualization
    top_sources_df = top_sources.reset_index()
    top_sources_df.columns = ['source', 'count']
    top_sources_df['description'] = top_sources_df['source'].map(server_names).fillna('Unknown')

    # Pass data to the template
    context = {
        'top_sources': top_sources_df.to_dict(orient='records'),  # Convert to a list of dictionaries
        'sum_source_value':sum_source_value
    }

    return render(request, 'temp/source_cat.html', context)

