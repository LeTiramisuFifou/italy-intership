import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re
import os

#path of log file
LOG_FILE = "test_syslog.log"

def process_logs(filepath):
    if not os.path.exists(filepath):
        print(f"Oops, can't find {filepath}. Do you have read permissions?")
        return None

    parsed_data = []
    
    # Basic regex to parse standard syslog format (date, host, process, message)
    log_pattern = re.compile(r'^(?P<date>[a-zA-Z]{3}\s+\d+\s\d{2}:\d{2}:\d{2})\s+(?P<host>\S+)\s+(?P<process>[^:]+):\s+(?P<message>.*)$')

    with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
        for line in file:
            match = log_pattern.match(line)
            if match:
                parsed_data.append(match.groupdict())

    # Chuck it all into a dataframe for easier manipulation
    df = pd.DataFrame(parsed_data)

    # Quick helper to guess the log level from the message text
    def extract_level(msg):
        msg_lower = msg.lower()
        if 'error' in msg_lower or 'fail' in msg_lower or 'critical' in msg_lower:
            return 'ERROR'
        elif 'warn' in msg_lower:
            return 'WARNING'
        return 'INFO'

    df['level'] = df['message'].apply(extract_level)
    return df

def generate_charts(df):
    sns.set_theme(style="darkgrid")

    # Chart 1: Error levels bar chart
    plt.figure(figsize=(8, 5))
    sns.countplot(data=df, x='level', hue='level', order=['INFO', 'WARNING', 'ERROR'], palette='viridis', legend=False)
    plt.title("Log Levels Distribution")
    plt.savefig('error_frequencies.png')
    plt.close()
    
    print("Charts have been generated successfully!")

if __name__ == "__main__":
    print("Starting log analysis...")
    df_logs = process_logs(LOG_FILE)
    
    if df_logs is not None and not df_logs.empty:
        generate_charts(df_logs)
        
        # Exporting just the errors to a CSV for keeping track
        errors_only = df_logs[df_logs['level'] == 'ERROR']
        errors_only.to_csv('exported_errors.csv', index=False)
        print("Error data exported to exported_errors.csv.")
    else:
        print("No data parsed. Check your log file format.")