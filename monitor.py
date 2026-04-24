import time
import psutil
import sqlite3
from database import DB_PATH, update_project_status, update_project_resources

def monitor_processes():
    while True:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id, pid, status FROM projects WHERE status = "running"')
        running_projects = cursor.fetchall()
        conn.close()
        
        for project_id, pid, status in running_projects:
            if pid:
                try:
                    process = psutil.Process(pid)
                    if process.is_running():
                        # Get CPU and Memory usage
                        cpu = process.cpu_percent(interval=0.1)
                        mem = process.memory_info().rss / (1024 * 1024) # MB
                        update_project_resources(project_id, cpu, mem)
                    else:
                        update_project_status(project_id, "stopped", None)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    update_project_status(project_id, "stopped", None)
        
        time.sleep(5) # More frequent updates for "real-time" feel

if __name__ == "__main__":
    print("@Pipin_o Monitor started...")
    monitor_processes()
