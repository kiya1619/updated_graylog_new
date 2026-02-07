
import pandas as pd
from .views import log_level_mapping
import re
from sqlalchemy import create_engine
from urllib.parse import quote
from django.http import JsonResponse
from django.shortcuts import render
from django.db import connection
from collections import Counter
from .visualize import normalize_level

db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")

database_error = {
  "Access denied for user", "Access denied for user (using password: YES)", 
        "No database selected", "Unknown database", "Table already exists", 
        "Unknown table", "Unknown column", "Duplicate column name", "Duplicate key name", 
        "Duplicate entry for key", "You have an error in your SQL syntax", "Query was empty", 
        "Not unique table/alias", "Invalid default value", "Invalid default value for column",
        "Too long column", "Too many columns", "Too many key parts", "Too many key parts specified", 
        "Too many key parts in a table", "Invalid table name", "Index length too long",   
        "Unknown character set", "Invalid time zone", "Invalid timezone conversion",   
        "Error in your SQL syntax", "Column count doesn't match value count", "Can't open file", 
        "Invalid SQLSTATE", "No data", "Unknown table type", "Access denied to database", 
        "Access denied to table", "Access denied to column", "Table doesn't exist",  
        "Can't create table", "Can't create database", "Invalid SQL statement", "Too many connections", 
        "Connection is not available", "Data too long for column", "Value out of range",
        "Invalid group function", "Incorrect number of arguments", "Incorrect table definition", 
        "Index already exists", "Can't delete file", "Can't create index", "Invalid index",   
        "Duplicate column", "Invalid key", "Foreign key constraint failure", "Key length too long", 
        "Invalid key length", "Invalid foreign key constraint", "Duplicate foreign key",
        "Can't create foreign key", "Incorrect foreign key", "Invalid data source", "Invalid handler", 
        "Incorrect syntax", "Invalid handle", "Access denied to stored procedure",
        "Stored procedure not found", "Invalid stored procedure", "Can't update stored procedure", 
        "Permission denied for stored procedure", "Can't drop stored procedure",
        "Can't create stored procedure", "Field not found", "Server shutdown", "Too many database connections", 
        "Incorrect data source", "Invalid SQL statement", "Invalid privilege",
        "Cannot find row in given table", "Unknown column", "Unknown column in field list","Lock wait timeout exceeded",
        "Deadlock found when trying to get lock", "Server gone away", "Too many open files", "Can't open table", 
    "Cannot connect to MySQL server", "Table is read only", "Table is full",     "Host is blocked", "Can't allocate memory", "Access denied for user to database", 
    "Query execution was interrupted", "Out of range value for column",     "Invalid connection string", "MySQL server has gone away (packet bigger than max allowed size)", 
    "Invalid data type for column", "Check constraint violation", "Can't drop database", 
    "Table already exists in the database", "Cannot update table",     "Lost connection to MySQL server during query", "Too many joins", "Unknown error", 
    "No matching row in the table"
    
}
network_error = {
    "Connection timeout", "Network unreachable", "Connection refused", "Connection reset", 
    "Host not found", "Connection aborted", "DNS lookup failure", "Connection lost", 
    "Network is down", "No route to host", "Port is closed", "Connection failed", 
    "Could not establish connection", "SSL handshake failure", "Timeout expired", 
    "Failed to connect to server", "Server not responding", "Connection closed by remote host", 
    "Network congestion", "Firewall blocking connection", "Connection throttling", 
    "IP address not allowed", "TCP connection reset", "Packet loss detected", 
    "Protocol error", "Out of memory", "Connection limit exceeded", "Connection pooling failed", 
    "Network protocol mismatch", "Transport error", "Socket error", "Unable to resolve host", 
    "TLS handshake error", "Connection timeout during handshake", "Unable to reach destination", 
    "Bad gateway", "Gateway timeout", "Network stack overflow", "Server timeout", 
    "Routing failure", "Failed to resolve domain", "Network authentication failed", 
    "Connection dropped", "Error establishing tunnel", "SSL certificate error", 
    "No network interface available", "Temporary network failure", "Bandwidth limit exceeded", 
    "Network interface error", "Network interface is down", "IP conflict detected", 
    "UDP connection error", "TCP timeout", "Failed to send data", "Failed to receive data", 
    "Ping request timed out", "Unreachable destination", "Server unreachable", "Route unavailable", 
    "Firewall block", "Unauthorized network access", "Too many open connections", 
    "Network error on transmission", "Failed to reconnect", "Data transfer error", 
    "Connection unstable", "Proxy server error", "Connection refused by proxy", 
    "Unable to reach DNS server", "Unexpected network disconnection"
    
    
}
authentication_error = {
    "Invalid credentials", "Authentication failed", "Login failed", "Incorrect username or password",
    "Account locked", "Account disabled", "Two-factor authentication failed", "Session expired",
    "Authentication timeout", "Invalid authentication token", "Token expired", 
    "Access denied", "Permission denied", "Authentication service unavailable", 
    "Invalid API key", "OAuth token error", "Login attempt exceeded", "Captcha validation failed",
    "User not found", "Invalid login attempt", "Authentication method not supported", 
    "Account not verified", "Account suspended", "Unrecognized device", "Password reset failed",
    "Invalid security answer", "Biometric authentication failed", "Security breach detected", 
    "Login attempts exceeded", "Invalid refresh token", "Failed to authenticate", "Login locked",
    "Authentication server error", "Authentication required", "Authorization failed", 
    "User authentication error", "SSL certificate error", "Unable to verify identity", 
    "Authentication expired", "Server refused connection", "Invalid session", "Access token revoked",
    "Missing credentials", "User not authorized", "User authentication required"
}
configuration_error = {
    "Invalid configuration", "Configuration file not found", "Missing configuration value",
    "Invalid configuration format", "Configuration error", "Failed to load configuration",
    "Incorrect settings", "Configuration mismatch", "Configuration not applied", 
    "Unsupported configuration option", "Syntax error in configuration file", 
    "Missing required parameter", "Configuration value out of range", "Invalid parameter value", 
    "Configuration conflict", "Failed to parse configuration", "Configuration update failed", 
    "Invalid default settings", "Permission denied to modify configuration", "Configuration file corrupted", 
    "Unable to read configuration", "Invalid config path", "Service misconfigured", 
    "Dependency missing in configuration", "Incorrect service configuration", 
    "Failed to apply changes to configuration", "Configuration timeout", "Default settings not found", 
    "Invalid environment configuration", "Network configuration error", "Configuration key missing",
    "Failed to save configuration", "Invalid input in configuration", "Configuration overwrite failed", 
    "Unresolved configuration variable", "Configuration not compatible with current version", 
    "Application misconfigured", "Configuration validation failed", "Failed to connect to config server",
    "System configuration error", "Service configuration conflict", "Configuration loading error",
    "Error reading config file", "Incompatible configuration settings", "Failed to initialize configuration", 
    "Configuration not found", "Configuration file read-only", "Database configuration error",
    "Application startup error due to configuration", "Resource allocation error in configuration"
}
disk_space_error = {
    "No space left on device", "Disk quota exceeded", "File system full", 
    "Failed to allocate memory", "Unable to write to disk", "Out of disk space", 
    "Disk write failed", "Disk is read-only", "I/O error", 
    "Insufficient storage available", "File too large", "Partition full", 
    "Unable to extend partition", "Temporary directory full", "Quota exceeded for user", 
    "Cannot create file, out of space", "Cannot open file, disk full", 
    "Device not ready", "Drive not accessible", "Disk error on write", 
    "Volume is full", "Write error on device", "Error writing to disk", 
    "Filesystem too large", "Directory entry full", "Swap space exhausted", 
    "Disk buffer overflow", "Maximum file size reached", "Disk threshold exceeded", 
    "Filesystem corrupt", "Insufficient disk resources", "Cannot save file", 
    "File system not mounted", "Disk unavailable", "Write cache full", 
    "Out of inodes", "Cannot allocate block", "Block allocation failed", 
    "Metadata space exhausted", "Disk resource busy", "File allocation table full",
    'error opening new segment file for wal'
}
database_error_regex = re.compile(r"(" + "|".join(map(re.escape, database_error)) + r")", re.IGNORECASE)
network_error_regex = re.compile(r"(" + "|".join(map(re.escape, network_error)) + r")", re.IGNORECASE)
authentication_error_regex = re.compile(r"(" + "|".join(map(re.escape, authentication_error)) + r")", re.IGNORECASE)
configuration_error_regex = re.compile(r"(" + "|".join(map(re.escape, configuration_error)) + r")", re.IGNORECASE)

def normalize_level(row):
        
        if pd.notna(row.get('winlogbeat_log_level')):
            # Convert the value to a string for consistent mapping
            winlog_level = str(row['winlogbeat_log_level'])
            return log_level_mapping.get(winlog_level, "INFO")

        # Check if 'level' exists and is not null
        elif pd.notna(row.get('level')):
            # Convert the value to a string for consistent mapping
            level = str(row['level'])
            return log_level_mapping.get(level, "INFO")

        # Default to 'INFO' if no valid log level is found
        
def categorize_error(message):
    message_lower = str(message).lower()
    
    if any(db_error.lower() in message_lower for db_error in network_error):
        return 'NetworkError'
    elif any(db_error.lower() in message_lower for db_error in database_error):
        return 'DatabaseError'
    elif any(db_error.lower() in message_lower for db_error in configuration_error):
        return 'ConfigurationError'
    elif any(db_error.lower() in message_lower for db_error in authentication_error):
        return 'AuthenticationError'
    elif any(db_error.lower() in message_lower for db_error in disk_space_error):
        return 'DiskSpaceError'



def get_top_sources():
    query = """
        SELECT source, COUNT(*) as count
        FROM logs
        GROUP BY source
        ORDER BY count DESC
        LIMIT 10;
    """
    with connection.cursor() as cursor:
        cursor.execute(query)
        top_sources = cursor.fetchall()

    # Prepare the data for the chart
    sources = [source[0] for source in top_sources]
    counts = [source[1] for source in top_sources]

    return sources, counts

def show(request):
    query = "SELECT timestamp, source, message,level FROM logs"
    logs_df = pd.read_sql(query, engine)
    
    logs_df['normalized_level'] = logs_df.apply(normalize_level, axis=1)
    severity_counts = logs_df['normalized_level'].value_counts()
    error = len(logs_df[logs_df['normalized_level'] == 'ERROR'])
    warning = len(logs_df[logs_df['normalized_level'] == 'WARNING'])
    info = len(logs_df[logs_df['normalized_level'] == 'INFO'])
    

    query = "SELECT timestamp, source, message FROM logs"

    logs_df = pd.read_sql(query, engine)
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)
    sources, counts = get_top_sources()
    # Raw SQL query to fetch the top 10 most frequent log sources
    def contains_error_type(message):
        """Check if a message contains any error keyword from the predefined sets."""
        message_lower = str(message).lower()
        if any(error.lower() in message_lower for error in database_error.union(network_error, authentication_error, configuration_error, disk_space_error)):
            return True
        return False
    logs_df['error_category'] = logs_df['message'].apply(categorize_error)
    # Filter the DataFrame for rows that contain errors
    error_logs = logs_df[logs_df['message'].apply(contains_error_type)]

    # Count the number of errors per source
    errors_per_source = error_logs['source'].value_counts().head(10)
    sourcess = errors_per_source.index.tolist()
    error_counts = errors_per_source.values.tolist()
    
    
    
    query = "SELECT timestamp, source, message, level FROM logs"
    
    # Assuming you have a database connection set up (e.g., with SQLAlchemy or Django ORM)
    logs_df = pd.read_sql(query, connection)

    # Apply the normalization function to the DataFrame
    logs_df['normalized_level'] = logs_df.apply(normalize_level, axis=1)

    # Calculate severity counts
    severity_counts = logs_df['normalized_level'].value_counts().to_dict()

    # Pass the severity counts to the template
    
    
    query = "SELECT timestamp, source, message, level FROM logs"
    
    # Assuming you have a database connection set up (replace 'connection' with your actual DB engine)
    logs_df = pd.read_sql(query, connection)
    
    # Categorize errors based on message content
    logs_df['error_category'] = logs_df['message'].apply(categorize_error)
    
    # Calculate the count of each error category
    error_cat = logs_df['error_category'].value_counts().to_dict()
    
    
    
    
    
    ######timely####
    def categorizee_error(message):
        message_lower = str(message).lower()

        # Categorizing error messages based on keywords
        if any(db_error.lower() in message_lower for db_error in network_error):
            return 'NetworkError'
        elif any(db_error.lower() in message_lower for db_error in database_error):
            return 'DatabaseError'
        elif any(db_error.lower() in message_lower for db_error in configuration_error):
            return 'ConfigurationError'
        elif any(db_error.lower() in message_lower for db_error in authentication_error):
            return 'AuthenticationError'
        elif any(db_error.lower() in message_lower for db_error in disk_space_error):
            return 'Diskspaceerror'     

    # Example query (replace this with your actual query and connection)
    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_sql(query, engine)

    # Convert the 'timestamp' column to datetime
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)

    # Apply categorize_error function
    logs_df['category'] = logs_df['message'].apply(categorizee_error)

    # Group by day, hour, and category
    logs_df['day_hour'] = logs_df['timestamp'].dt.strftime('%Y-%m-%d %I:%M %p')
    error_trendss = logs_df.groupby(['day_hour', 'category']).size().unstack(fill_value=0)

    # Convert the error_trends DataFrame to JSON format
    error_trends_json = error_trendss.reset_index().to_dict(orient='records')
    logs_df = logs_df.sort_values(by='timestamp', ascending=False)  # Sort by timestamp in descending order

    logs_list = logs_df.to_dict(orient="records")
    cnt = len(logs_list)
    
    

 
    
   
    context = {
        'sources':sources,
        'sourcess':sourcess,
        'counts':counts,
        'error_counts':error_counts,
        'severity_counts':severity_counts,
        'error_cat':error_cat,
        'error_trends_json':error_trends_json,
        'cnt':cnt,
        'error':error,
        'warning':warning,
        'info':info

    }
    return render(request, 'temp/dashboard2.html',context)

