import requests
import base64

class GitHubManager:
    def __init__(self, token):
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"

    def get_user_profile(self):
        url = f"{self.base_url}/user"
        response = requests.get(url, headers=self.headers)
        return response.json() if response.status_code == 200 else None

    def get_user_repos(self):
        url = f"{self.base_url}/user/repos?sort=updated&per_page=20"
        response = requests.get(url, headers=self.headers)
        return response.json() if response.status_code == 200 else None

    def create_repo(self, name, description="", private=False):
        url = f"{self.base_url}/user/repos"
        data = {"name": name, "description": description, "private": private}
        response = requests.post(url, headers=self.headers, json=data)
        return response.status_code == 201

    def delete_repo(self, owner, repo_name):
        url = f"{self.base_url}/repos/{owner}/{repo_name}"
        response = requests.delete(url, headers=self.headers)
        return response.status_code == 204

    def get_repo_details(self, owner, repo_name):
        url = f"{self.base_url}/repos/{owner}/{repo_name}"
        response = requests.get(url, headers=self.headers)
        return response.json() if response.status_code == 200 else None

    def get_repo_contents(self, owner, repo_name, path=""):
        url = f"{self.base_url}/repos/{owner}/{repo_name}/contents/{path}"
        response = requests.get(url, headers=self.headers)
        return response.json() if response.status_code == 200 else None

    def get_branches(self, owner, repo_name):
        url = f"{self.base_url}/repos/{owner}/{repo_name}/branches"
        response = requests.get(url, headers=self.headers)
        return response.json() if response.status_code == 200 else None

    def get_pull_requests(self, owner, repo_name):
        url = f"{self.base_url}/repos/{owner}/{repo_name}/pulls"
        response = requests.get(url, headers=self.headers)
        return response.json() if response.status_code == 200 else None

    def get_issues(self, owner, repo_name):
        url = f"{self.base_url}/repos/{owner}/{repo_name}/issues"
        response = requests.get(url, headers=self.headers)
        return response.json() if response.status_code == 200 else None

    def push_file(self, owner, repo_name, path, content, message="Update from SPID3R-OS"):
        url = f"{self.base_url}/repos/{owner}/{repo_name}/contents/{path}"
        response = requests.get(url, headers=self.headers)
        sha = response.json().get('sha') if response.status_code == 200 else None
        encoded_content = base64.b64encode(content.encode('utf-8')).decode('utf-8')
        data = {"message": message, "content": encoded_content}
        if sha: data["sha"] = sha
        response = requests.put(url, headers=self.headers, json=data)
        return response.status_code in [200, 201]
