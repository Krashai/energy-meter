"""
Database Backup Utility for Energy Monitor.

This script creates a full SQL dump of the TimescaleDB database.
It saves the file on the HOST machine (e.g. Raspberry Pi or your PC) 
in a 'backups' folder within the project directory.

The redirection operator '>' ensures data flows out of the container 
directly to your physical storage.
"""

import os
import subprocess
from datetime import datetime

def run_backup():
    # Configuration
    container_name = "energy_timescaledb"
    db_user = "energy"
    db_name = "energy_monitor"
    
    # 1. Determine the path on the HOST machine
    # This will create a 'backups' folder in the current working directory
    base_dir = os.getcwd()
    backup_dir = os.path.join(base_dir, "backups")
    
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
        print(f"Created directory on host: {backup_dir}")

    # 2. Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"energy_monitor_backup_{timestamp}.sql"
    filepath = os.path.join(backup_dir, filename)

    print(f"Starting database export...")
    print(f"Source (Container): {container_name}")
    print(f"Destination (Host): {filepath}")

    # 3. Construct the docker command
    # -T is for non-interactive (important for pipes/redirection)
    # We use shell=True to allow the '>' redirection to be handled by the host OS
    command = f"docker exec -T {container_name} pg_dump -U {db_user} {db_name} > "{filepath}""

    try:
        # Run the command
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        
        # 4. Verify the result
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath) / (1024 * 1024)  # Size in MB
            if file_size > 0:
                print(f"✅ Backup successful!")
                print(f"📊 File size: {file_size:.2f} MB")
            else:
                print(f"⚠️ Warning: Backup file created but it is empty (0 MB).")
        else:
            print(f"❌ Error: Backup file was not created.")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Backup failed!")
        print(f"Error details: {e.stderr}")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")

def cleanup_old_backups(limit=5):
    """Keep only the N most recent backup files."""
    backup_dir = os.path.join(os.getcwd(), "backups")
    if not os.path.exists(backup_dir):
        return

    # List all sql files in backup directory
    backups = [
        os.path.join(backup_dir, f) 
        for f in os.listdir(backup_dir) 
        if f.startswith("energy_monitor_backup_") and f.endswith(".sql")
    ]
    
    # Sort by modification time (oldest first)
    backups.sort(key=os.path.getmtime)
    
    # Remove oldest if limit exceeded
    if len(backups) > limit:
        to_delete = backups[:-limit]
        for b in to_delete:
            try:
                os.remove(b)
                print(f"🧹 Removed old backup: {os.path.basename(b)}")
            except Exception as e:
                print(f"⚠️ Failed to delete {b}: {e}")

if __name__ == "__main__":
    run_backup()
    cleanup_old_backups(limit=5)
