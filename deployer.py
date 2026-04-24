import os
import subprocess
import shutil
import git
import psutil
import zipfile
from database import update_project_status

PROJECTS_DIR = "/home/ubuntu/telegram_hosting_platform/projects"
LOGS_DIR = "/home/ubuntu/telegram_hosting_platform/logs"

def clone_repo(repo_url, project_name):
    project_path = os.path.join(PROJECTS_DIR, project_name)
    if os.path.exists(project_path):
        shutil.rmtree(project_path)
    git.Repo.clone_from(repo_url, project_path)
    return project_path

def extract_zip(zip_path, project_name):
    project_path = os.path.join(PROJECTS_DIR, project_name)
    if os.path.exists(project_path):
        shutil.rmtree(project_path)
    os.makedirs(project_path)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(project_path)
    return project_path

def save_requirements(project_path, content):
    req_file = os.path.join(project_path, "requirements.txt")
    with open(req_file, "w") as f:
        f.write(content)
    return req_file

def detect_entry_points(project_path):
    common_names = ["main.py", "app.py", "bot.py", "run.py", "index.py"]
    found = []
    for root, dirs, files in os.walk(project_path):
        # Only look in the root directory for simplicity
        if root == project_path:
            for file in files:
                if file in common_names:
                    found.append(file)
            break
    return found

def install_requirements(project_path, log_callback=None):
    req_file = os.path.join(project_path, "requirements.txt")
    if os.path.exists(req_file):
        # Create virtual environment
        if log_callback: log_callback("Creating virtual environment...")
        venv_path = os.path.join(project_path, "venv")
        subprocess.run(["python3", "-m", "venv", venv_path], check=True)
        
        # Install requirements
        if log_callback: log_callback("Installing dependencies (this may take a moment)...")
        pip_path = os.path.join(venv_path, "bin", "pip")
        
        process = subprocess.Popen(
            [pip_path, "install", "-r", req_file],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        for line in process.stdout:
            if log_callback:
                log_callback(line.strip())
        
        process.wait()
        if process.returncode == 0:
            if log_callback: log_callback("Dependencies installed successfully!")
            return True
        else:
            if log_callback: log_callback("Failed to install dependencies.")
            return False
    return False

def start_project(project_id, project_name, entry_point):
    project_path = os.path.join(PROJECTS_DIR, project_name)
    venv_path = os.path.join(project_path, "venv")
    python_path = os.path.join(venv_path, "bin", "python") if os.path.exists(venv_path) else "python3"
    
    log_file = os.path.join(LOGS_DIR, f"{project_name}.log")
    
    with open(log_file, "a") as f:
        process = subprocess.Popen(
            [python_path, entry_point],
            cwd=project_path,
            stdout=f,
            stderr=f,
            start_new_session=True
        )
    
    update_project_status(project_id, "running", process.pid)
    return process.pid

def stop_project(project_id, pid):
    try:
        parent = psutil.Process(pid)
        for child in parent.children(recursive=True):
            child.terminate()
        parent.terminate()
        update_project_status(project_id, "stopped", None)
        return True
    except psutil.NoSuchProcess:
        update_project_status(project_id, "stopped", None)
        return False

def get_logs(project_name, lines=50):
    log_file = os.path.join(LOGS_DIR, f"{project_name}.log")
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            return "".join(f.readlines()[-lines:])
    return "No logs found."
