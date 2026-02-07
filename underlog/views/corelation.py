import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote
from django.shortcuts import render

# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")

log_level_mapping_ipdated = {
    "information": "6",
    "warn": "4",
    "warning": "4",
    "error": "3",
    "critical": "2",
    "emergency": "2",
    "6": '6',
    "5": "5",
    "4": "4",
    "3": "3",
    "2": "2",
    "1": "1",
}

def new(request):
    # Query logs for a specific source
    query = "SELECT * FROM logs WHERE source='INFRA-NKW-99'"
    logs_df = pd.read_csv("C:\\Users\\user\\Desktop\\updated_graylog\\underlog\\static\\logs\\processed_logs11111.csv")

    # Localize the timestamp to UTC if it's naive (without timezone info)
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], utc=True)

    # Convert to your desired timezone
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa')

    # Extract hour, day, and week
    logs_df['hour'] = logs_df['timestamp'].dt.hour
    logs_df['day'] = logs_df['timestamp'].dt.day
    logs_df['week'] = logs_df['timestamp'].dt.isocalendar().week  # Use .isocalendar().week instead of .week

    # Function to normalize log levels
    def normalize_level(row):
        # Check if 'winlogbeat_log_level' exists and is not null
        if pd.notna(row['winlogbeat_log_level']):
            winlog_level = str(row['winlogbeat_log_level'])
            return log_level_mapping_ipdated.get(winlog_level, "INFO")
        # Check if 'level' exists and is not null
        elif pd.notna(row['level']):
            level = str(row['level'])
            return log_level_mapping_ipdated.get(level, "INFO")
        # Default to 'INFO' if no valid log level is found
        return "Unknown"

    # Apply the normalization function to the dataframe
    logs_df['normalized_level'] = logs_df.apply(normalize_level, axis=1)

    # Calculate correlation matrix between normalized log level and time-related features
    correlation_matrix = logs_df[['normalized_level', 'hour', 'day', 'week']].corr()

    # Print the correlation matrix to the console
    print(correlation_matrix)

    # Render the template and pass the correlation matrix to the context
    return render(request, 'temp/corelation.html', {'correlation_matrix': correlation_matrix.to_html()})
