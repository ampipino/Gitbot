import time
import requests
import sqlite3
import os
from database import DB_PATH, get_github_token
from deployer import clone_repo, install_requirements, start_project, stop_project

def check_for_updates():
    while True:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id, user_id, name, repo_url, entry_point, pid FROM projects WHERE repo_url LIKE "http%"')
        projects = cursor.fetchall()
        conn.close()
        
        for p_id, u_id, name, repo_url, entry_point, pid in projects:
            token = get_github_token(u_id)
            if not token: continue
            
            # Extract owner and repo from URL
            parts = repo_url.rstrip('/').split('/')
            owner, repo = parts[-2], parts[-1]
            
            url = f"https://api.github.com/repos/{owner}/{repo}/commits/main"
            headers = {"Authorization": f"token {token}"}
            
            try:
                response = requests.get(url, headers=headers)
                if response.status_code == 200:
                    latest_sha = response.json()['sha']
                    # Check if we have a stored SHA (could add to DB)
                    # For now, we'll just simulate the check logic
                    # In a real app, you'd store the last_sha in the projects table
                    pass
            except Exception:
                pass
        
        time.sleep(60) # Check every minute

if __name__ == "__main__":
    print("@Pipin_o Poller started...")
    check_for_updates()
