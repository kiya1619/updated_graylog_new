from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
import re
import pandas as pd
import plotly.io as pio
import plotly.express as px
import datetime
import plotly.graph_objects as go
from sqlalchemy import create_engine
from urllib.parse import quote
from .views import log_level_mapping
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
database_error_regex = re.compile(r"(" + "|".join(map(re.escape, database_error)) + r")", re.IGNORECASE)
network_error_regex = re.compile(r"(" + "|".join(map(re.escape, network_error)) + r")", re.IGNORECASE)
authentication_error_regex = re.compile(r"(" + "|".join(map(re.escape, authentication_error)) + r")", re.IGNORECASE)
configuration_error_regex = re.compile(r"(" + "|".join(map(re.escape, configuration_error)) + r")", re.IGNORECASE)


# PostgreSQL Configuration
db_host = "localhost"
db_name = "graylog"
db_user = "postgres"
db_password = quote("admin@123")
engine = create_engine(f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}")

log_level_mapping = {
    "info": "INFO",
    "error": "ERROR",
    "warning": "WARNING",
    "critical": "CRITICAL",
    "debug": "DEBUG"
}

def normalize_level(row):
    """
    Normalize log level from multiple sources:
    - 'winlogbeat_log_level' column
    - 'level' column
    - 'lvl=...' in message
    - fallback keywords in message
    """
    # 1. Check winlogbeat_log_level column
    if pd.notna(row.get('winlogbeat_log_level')):
        lvl = str(row['winlogbeat_log_level']).upper()
        return {"INFO":"INFO", "ERROR":"ERROR","WARN":"WARNING",
                "WARNING":"WARNING","DEBUG":"DEBUG","CRITICAL":"CRITICAL"}.get(lvl, "INFO")

    # 2. Check level column
    if pd.notna(row.get('level')):
        lvl = str(row['level']).upper()
        return {"INFO":"INFO", "ERROR":"ERROR","WARN":"WARNING",
                "WARNING":"WARNING","DEBUG":"DEBUG","CRITICAL":"CRITICAL"}.get(lvl, "INFO")

    # 3. Try regex in message
    message = str(row.get('message', ''))
    match = re.search(r"lvl=(info|error|warn|warning|debug|critical)", message, re.IGNORECASE)
    if match:
        lvl = match.group(1).upper()
        return "WARNING" if lvl == "WARN" else lvl

    # 4. Fallback keyword detection
    msg_lower = message.lower()
    if "no space left on device" in msg_lower:
        return "CRITICAL"
    if "error" in msg_lower:
        return "ERROR"
    if "warn" in msg_lower:
        return "WARNING"
    if "debug" in msg_lower:
        return "DEBUG"
    if "info" in msg_lower:
        return "INFO"

    # Default
    return "INFO"

@login_required
def show(request):
    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_sql(query, engine)
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)
    if logs_df['timestamp'].isnull().any():
        print("Invalid timestamps found. Dropping these rows.")
        logs_df = logs_df.dropna(subset=['timestamp'])
        
#############all sources that contibute log##########
    #error_logs = logs_df[logs_df['message'].str.contains('error', case=False, na=False)]
    top_sources = logs_df['source'].value_counts().head(10).reset_index()
    top_sources.columns = ['Source', 'Log Count']
    
    fig = px.bar(
    top_sources,
    x='Source',
    y='Log Count',
    title='Top 10 Sources Contributing to Logs',
    text='Log Count',
    color='Source',
    color_continuous_scale='Blues'
         )
    fig.update_layout(
    title_font_size=18,
    xaxis_title='Source',
    yaxis_title='Number of Logs',
    xaxis_tickangle=45
)
    top_sources = logs_df['source'].value_counts().head(10)

    fig = go.Figure(
        data=[go.Bar(x=top_sources.index, y=top_sources.values, marker=dict(color='skyblue'))],
        layout=go.Layout(
            title='Top 10 Sources Contributing to Logs',
            xaxis=dict(title='Source'),
            yaxis=dict(title='Number of Logs'),
        ),
    )

    plot_div = pio.to_html(fig, full_html=False)
    


#########################################################################################################


    def categorize_error(message):
        
        message_lower = str(message).lower()
        """Function to categorize error messages based on keywords."""
        
       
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

              
        
    
        
    logs_df['error_category'] = logs_df['message'].apply(categorize_error)
    error_counts = logs_df['error_category'].value_counts()
    ##########################################################################################
    #                                                                                        #
    #                                Error Category                                          #
    #                                                                                        #
    ##########################################################################################
    fig = go.Figure(data=[go.Bar(
    x=error_counts.index,  # Error categories
    y=error_counts.values,  # Frequency of each error category
    marker=dict(color='skyblue'),
    text=error_counts.values,  # Display the values on top of the bars
    textposition='outside',
    )])

    # Update the layout of the chart
    fig.update_layout(
        title="Error  Category",
        xaxis_title="Error Type",
        yaxis_title="Frequency",
        xaxis_tickangle=45,
        plot_bgcolor='white',  # Set plot background to white
        paper_bgcolor='white',  # Set entire figure background to white
        title_font_size=18,
        xaxis_title_font_size=12,
        yaxis_title_font_size=12,
        margin=dict(l=50, r=50, t=5, b=50)
    )

    # Convert the Plotly figure to HTML for embedding or rendering in your template
    error_cat = pio.to_html(fig, full_html=False)
    

    ##########################################################################################
    #                                                                                        #
    #                                log contibution for error                               #
    #                                                                                        #
    ##########################################################################################

    def contains_error_type(message):
        """Check if a message contains any error keyword from the predefined sets."""
        message_lower = str(message).lower()
        if any(error.lower() in message_lower for error in database_error.union(network_error, authentication_error, configuration_error, disk_space_error)):
            return True
        return False

    # Filter the DataFrame for rows that contain errors
    error_logs = logs_df[logs_df['message'].apply(contains_error_type)]

    # Count the number of errors per source
    errors_per_source = error_logs['source'].value_counts().head(10)

    # Create a bar chart for errors per source
    fig = go.Figure(
        data=[go.Bar(x=errors_per_source.index, y=errors_per_source.values, marker=dict(color='skyblue'))],
        layout=go.Layout(
            title='Top 10 Sources Contributing to Errors',
            xaxis=dict(title='Source'),
            yaxis=dict(title='Number of Errors'),
            xaxis_tickangle=-45
        ),
    )

    # Convert the Plotly figure to HTML for rendering in the template
    plot_div_source_errors = pio.to_html(fig, full_html=False)

    ##########################################################################################
    #                                                                                        #
    #                       Error category in pie-chart                                      #
    #                                                                                        #
    ##########################################################################################
    
    fig = go.Figure(data=[go.Pie(
    labels=error_counts.index,  # Error categories
    values=error_counts.values,  # Frequency of each error category
    marker=dict(colors=['skyblue', 'lightgreen', 'lightcoral', 'lightyellow', 'lightgray']),
    hole=0.3  # Create a donut chart effect
    )])

    # Update the layout of the pie chart
    fig.update_layout(
        title="Error Categories Distribution",
        title_font_size=18,
        plot_bgcolor='white',  # Set plot background to white
        paper_bgcolor='white',  # Set entire figure background to white
        margin=dict(l=50, r=50, t=50, b=50)
    )

    # Convert the figure to HTML for embedding or rendering in your template
    pie_chart_html = pio.to_html(fig, full_html=False)
   



    ##########################################################################################
    #                                                                                        #
    #                        Hourly Frequency of error logs                                  #
    #                                                                                        #
    ##########################################################################################
                        
    def categorizee_error(message):
        
        message_lower = str(message).lower()
        """Function to categorize error messages based on keywords."""
        
       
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
      
    
    query = "SELECT timestamp, source, message FROM logs"
    logs_df = pd.read_sql(query, engine)

    # Convert the 'timestamp' column to datetime

    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], errors='coerce', utc=True)
    logs_df['timestamp'] = logs_df['timestamp'].dt.tz_convert('Africa/Addis_Ababa').dt.tz_localize(None)

    # Filter only logs containing the word 'error'

    # Add a category column
    logs_df['category'] = logs_df['message'].apply(categorizee_error)


    # Filter logs with valid categories (optional: exclude GeneralError if desired)
    categorized_logs_df = logs_df

    # Group by day, hour, and category
    categorized_logs_df['day_hour'] = categorized_logs_df['timestamp'].dt.strftime('%Y-%m-%d %I:%M %p')
    error_trends = categorized_logs_df.groupby(['day_hour', 'category']).size().unstack(fill_value=0)

    # Debug: Check the grouped data
 

    # Create the Plotly figure
    fig = go.Figure()

    for category in error_trends.columns:
        fig.add_trace(go.Scatter(
            x=error_trends.index,
            y=error_trends[category],
            mode='lines+markers',
            name=category
        ))

    # Update the layout
    fig.update_layout(
        title="Error Trends by Day and Hour (Categorized)",
        xaxis=dict(title="Date and Hour", tickangle=45),
        yaxis=dict(title="Error Count"),
        showlegend=True,
        template="plotly_dark"
    )

    # Check raw counts

    # Convert the Plotly figure to HTML for embedding or rendering in your template
    plot_html = pio.to_html(fig, full_html=False)
    ##########################################################################################
    #                                                                                        #
    #                            Severity Distribution                                       #
    #                                                                                        #
    ##########################################################################################
      
    query = "SELECT timestamp, source, message,level FROM logs"
    logs_df = pd.read_sql(query, engine)
    

    # Apply the function to normalize log levels in the DataFrame
    
    logs_df['normalized_level'] = logs_df.apply(normalize_level, axis=1)
    #logs_df['normalized_level'] = logs_df['normalized_level'].str.lower()

    severity_counts = logs_df['normalized_level'].value_counts()
    print(severity_counts)

    fig_severity = go.Figure(
    data=[go.Bar(
        x=severity_counts.index,
        y=severity_counts.values,
        marker=dict(color=['skyblue', 'skyblue', 'skyblue', 'skyblue', 'skyblue']),
        text=severity_counts.values,
        textposition='outside',
        hoverinfo='x+y+text'
    )],
    layout=go.Layout(
        title="Log Distribution by Severity Level",
        title_x=0.5,
        title_font_size=16,
        xaxis_title="Severity Level",
        yaxis_title="Number of Logs",
        xaxis=dict(tickangle=45),
        margin=dict(l=0, r=0, t=50, b=50)
    ),
)
    plot_div_severity = pio.to_html(fig_severity, full_html=False)



    context = {
        
        'plot_image': 'images/error_types_plot.png',
        'error_types_plot': 'images/error_types.png',  # Path to the saved plot
 
        'ip_error_plot' : 'images/ip_error_plot.png',
        'plot_div': plot_div,
        'plot_div_source_errors':plot_div_source_errors,
        'severity_counts' : severity_counts,
        'top_sources_plot': 'images/top10.png',
        'top_error_sources': 'images/toperror.png',
        'severity': 'images/severity.png',
        'error_frequency_plot': 'images/error_frequency.png',
        'severity_image': 'images/severity_distribution.png',
        'source_image': 'images/error_sources.png',
        'hourly_errorr':'images/hourly_error.png',
        'serverity_plot':'images/severity_chart.png',
        'plot_div_severity':plot_div_severity,
        'plot_html':plot_html,
        'error_cat': error_cat,
        'pie_chart_html':pie_chart_html,
        #'plot_div_error_frequency':plot_div_error_frequency,
       
    }
    
    return render(request, 'temp/show.html', context)