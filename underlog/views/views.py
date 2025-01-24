import os
import pandas as pd
from django.conf import settings
from django.shortcuts import render, redirect
from django.core.paginator import Paginator
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib
from django.http import HttpResponse
from django.core.mail import send_mail
import requests
from datetime import datetime
import re
import csv
from django.core.mail.backends.smtp import EmailBackend
from sqlalchemy import create_engine
from urllib.parse import quote
from django.contrib.auth.models import User, Group
from django.contrib.auth import authenticate, login, logout
from django.utils.cache import patch_cache_control


from django.contrib.auth.decorators import login_required, user_passes_test, permission_required    

# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")


#testing threshold 



matplotlib.use('Agg')

log_level_mapping = {
    "information": "INFO",
    "debug": "DEBUG",
    "notice": "INFO",
    "warn": "WARNING",
    "warning": "WARNING",
    "error": "ERROR",
    "critical": "CRITICAL",
    "emergency": "CRITICAL",
    "6.0": "INFO",   # Informational
    "5.0": "INFO",   # Notice
    "4.0": "WARNING",  # Warning
    "3.0": "ERROR",  # Error
    "2.0": "CRITICAL",  # Critical
    "1.0": "CRITICAL",  # Alert
    "0.0": "CRITICAL",  # Emergency
    "6": "INFO",   # Informational
    "5": "INFO",   # Notice
    "4": "WARNING",  # Warning
    '3': "ERROR",  # Error
    "2": "CRITICAL",  # Critical
    "1": "CRITICAL",  # Alert
    "0": "CRITICAL",
}


server_names = {
        'hq-osm-t03': 'Icinga Server',
        'hq-glg-t01': 'Graylog Server',
        'ITSMCC_PC08': 'Tsegaye PC',
        'ISMD-ISMCCD-MA.awash.local': 'Mohammednur pc',
        'INFDIR_NM_PC09' : 'Abdisa Window',
        "HQ-ISM-T01":'Windows Server',
    }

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

nginx_error = {
    "502 Bad Gateway", "504 Gateway Timeout",  "500 Internal Server Error", "403 Forbidden",  "404 Not Found",  "Connection refused", "Upstream timed out",  "Connection reset by peer",
    "No such file or directory",  "Nginx worker process exited on signal", "Too many open files",  "Unable to bind to port", "Access denied by rule", "Nginx configuration test failed",
    "Invalid or unexpected token", "Broken pipe",  "Permission denied",
    "Failed to start Nginx service",     "Invalid SSL certificate",  "SSL handshake failed","Host not found in upstream",     "Invalid number of arguments",  "Unknown directive",    "Client sent too large request body",
    "Client sent invalid request",    "Connection to upstream failed",    "Upstream sent invalid response",   "Header too large",   "Read-only file system",    "File not found",   "Cannot allocate memory",   "Invalid PID file", 
    "Timeout connecting to upstream",  "Empty or invalid server response", 
    "Request entity too large",     "Socket is not connected",
    "Upstream server temporarily disabled",   "Upstream server is unreachable",
    "Connection timed out while reading response header",  "Client prematurely closed connection",
    "Bind address already in use", "Invalid host header", "Upstream sent too big header",   "Rewrite or redirect loop detected",
    "Unable to start worker processes", "Nginx stopped unexpectedly",  "Malformed request",  "Invalid cache configuration",
    "Cache directory not writable", "Proxy buffer exceeded"
}
database_error_regex = re.compile(r"(" + "|".join(map(re.escape, database_error)) + r")", re.IGNORECASE)
network_error_regex = re.compile(r"(" + "|".join(map(re.escape, network_error)) + r")", re.IGNORECASE)
authentication_error_regex = re.compile(r"(" + "|".join(map(re.escape, authentication_error)) + r")", re.IGNORECASE)
configuration_error_regex = re.compile(r"(" + "|".join(map(re.escape, configuration_error)) + r")", re.IGNORECASE)

query = "SELECT timestamp, source, message FROM logs"
logs_df = pd.read_sql(query, engine)

logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)

def is_not_staff(user):
    return  user.groups.filter(name='admin').exists()
severity_keywords =  {
        "Critical": ["critical", "fatal", "emergency"],
        "High": ["high", "severe", "major"],
        "Medium": ["medium", "moderate", "warning"],
        "Low": ["low", "minor", "info", "notice"]
    } 




def export_error_logs_csv(request, error_type):
    # Read the logs CSV (or use the already filtered logs if they are passed in context)
    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_sql(query, engine)
    # Ensure the timestamp column is correctly parsed and localized
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)

    # Categorize the errors
    def categorize_error(message):
        message_lower = str(message).lower()
        if any(db_error.lower() in message_lower for db_error in network_error):
            return 'NetworkError'
        elif any(db_error.lower() in message_lower for db_error in database_error):
            return 'DatabaseError'
        elif any(db_error.lower() in message_lower for db_error in authentication_error):
            return 'AuthenticationError'
        elif any(db_error.lower() in message_lower for db_error in configuration_error):
            return 'ConfigurationError'
        elif any(db_error.lower() in message_lower for db_error in disk_space_error):
            return 'Diskspaceerror'
        else:
            return 'GeneralError'

    # Apply the categorization function to each log message
    logs_df['error_type'] = logs_df['message'].apply(categorize_error)

    # Filter the logs based on the requested error category
    error_logs = logs_df[logs_df['error_type'] == error_type]


    # Convert to list of dicts for CSV export
    logs = error_logs.to_dict('records')


    if not logs:
        return HttpResponse(f"No {error_type} logs to export.", status=400)

    # Create a response object with CSV content type
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{error_type}_logs.csv"'

    # Write data to CSV
    writer = csv.writer(response)

    # Write the header (column names) correctly as a list
    writer.writerow(error_logs.columns.to_list())  # Convert columns to a list

    # Write data rows
    for log in logs:
        writer.writerow(log.values())  # Write each log entry's values

    return response

def export_all_logs_csv(request):
    # Read the entire logs DataFrame
    query = "SELECT timestamp, source, message, level FROM logs"
    logs_df = pd.read_sql(query, engine)    
    # Create a response object with CSV content type
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="all_logs.csv"'

    # Create a CSV writer
    writer = csv.writer(response)
    
    # Write the header (column names)
    writer.writerow(logs_df.columns)
    
    # Write data rows
    for log in logs_df.itertuples(index=False, name=None):  # Efficient way to iterate through rows
        writer.writerow(log)
    
    return response
def logout_view(request):
    # Log the user out
    next_url = request.GET.get('next', '/accounts/login/')  # Default to login page if 'next' is not set
    
    # Log out the user
    logout(request)
    
    # Redirect to the login page with the 'next' parameter
    response =  redirect(f'{next_url}')
    patch_cache_control(response, no_cache=True, no_store=True, must_revalidate=True)
    
    return response


def profile(request):
    return render(request, 'temp/profile.html')

def permission_denied(request):
    return render(request, 'temp/permission_denied.html')
from .visualize import normalize_level
def export_level_log(request, log_level):
    
    query = "SELECT timestamp, source, message, winlogbeat_log_level, level FROM logs"
    logs_df = pd.read_sql(query, engine)
    
    logs_df['normalized_level'] = logs_df.apply(normalize_level, axis=1)

    leveled_logs = logs_df[logs_df['normalized_level'] == log_level]
    logs_level = leveled_logs.to_dict('records')
    
    if not logs_level:
        return HttpResponse(f"No {log_level} logs to export.", status=400)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{log_level}_logs.csv"'

    # Write data to CSV
    writer = csv.writer(response)

    # Write the header (column names) correctly as a list
    writer.writerow(leveled_logs.columns.to_list())  # Convert columns to a list

    # Write data rows
    for log in logs_level:
        writer.writerow(log.values())  # Write each log entry's values

    return response

    
   

        
    
    
    
    
