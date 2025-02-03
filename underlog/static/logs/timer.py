
import subprocess
import time

while True:
    # Run your Python script
    subprocess.run(['python', 'C:\\Users\\abdisash\\Desktop\\updated_graylog\\underlog\\static\\logs\\log.py'])
    
    # Wait for 5 minutes (300 seconds) before running the script again
    time.sleep(60)  # Sleep for 5 minutes
    
