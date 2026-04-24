import sqlite3
import os

DB_PATH = "/home/ubuntu/telegram_hosting_platform/platform.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Users table for GitHub tokens
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            github_token TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    # Projects table with resource monitoring
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            repo_url TEXT,
            entry_point TEXT,
            status TEXT DEFAULT 'stopped',
            pid INTEGER DEFAULT NULL,
            cpu_usage REAL DEFAULT 0.0,
            mem_usage REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def set_github_token(user_id, token):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT OR REPLACE INTO users (user_id, github_token) VALUES (?, ?)', (user_id, token))
    conn.commit()
    conn.close()

def get_github_token(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT github_token FROM users WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def add_project(user_id, name, repo_url, entry_point):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO projects (user_id, name, repo_url, entry_point)
        VALUES (?, ?, ?, ?)
    ''', (user_id, name, repo_url, entry_point))
    project_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return project_id

def get_user_projects(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM projects WHERE user_id = ?', (user_id,))
    projects = cursor.fetchall()
    conn.close()
    return projects

def get_project(project_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM projects WHERE id = ?', (project_id,))
    project = cursor.fetchone()
    conn.close()
    return project

def update_project_status(project_id, status, pid=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE projects SET status = ?, pid = ? WHERE id = ?', (status, pid, project_id))
    conn.commit()
    conn.close()

def update_project_resources(project_id, cpu, mem):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE projects SET cpu_usage = ?, mem_usage = ? WHERE id = ?', (cpu, mem, project_id))
    conn.commit()
    conn.close()

def delete_project(project_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM projects WHERE id = ?', (project_id,))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
