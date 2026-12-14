from pathlib import Path
from urllib.parse import quote
import os
import platform
import shutil
import subprocess
import tempfile
import urllib.request


class GitHubAPI:
    def __init__(self, owner: str, repo: str, branch: str = "main", timeout: int = 20):
        self.owner = owner
        self.repo = repo
        self.branch = branch
        self.timeout = timeout

    def raw_url(self, path: str) -> str:
        safe_path = "/".join(quote(part, safe="") for part in str(path).strip("/").split("/"))
        return f"https://raw.githubusercontent.com/{quote(self.owner)}/{quote(self.repo)}/{quote(self.branch)}/{safe_path}"

    def api_url(self, path: str) -> str:
        safe_path = "/".join(quote(part, safe="") for part in str(path).strip("/").split("/"))
        return f"https://api.github.com/repos/{quote(self.owner)}/{quote(self.repo)}/contents/{safe_path}?ref={quote(self.branch)}"

    def download(self, path: str) -> bytes:
        request = urllib.request.Request(self.raw_url(path), headers={"User-Agent": "PLPOS-Python"})
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return response.read()

    def upload(self, path: str, content: bytes, message: str, token: str) -> dict:
        import json
        import base64
        url = self.api_url(path).split("?")[0]
        payload = {
            "message": message,
            "content": base64.b64encode(content).decode("ascii"),
            "branch": self.branch,
        }
        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "PLPOS-Python",
                "Content-Type": "application/json",
            },
            method="PUT",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))


class OSAPI:
    def system_info(self) -> dict:
        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "python": platform.python_version(),
            "processor": platform.processor(),
        }

    def home(self) -> Path:
        return Path.home()

    def reboot(self) -> None:
        if platform.system() == "Windows":
            subprocess.Popen(["shutdown", "/r", "/t", "0"])
        else:
            subprocess.Popen(["sh", "-c", "systemctl reboot >/dev/null 2>&1 || reboot"])

    def shutdown(self) -> None:
        if platform.system() == "Windows":
            subprocess.Popen(["shutdown", "/s", "/t", "0"])
        else:
            subprocess.Popen(["sh", "-c", "systemctl poweroff >/dev/null 2>&1 || poweroff"])

    def open_path(self, path: Path) -> None:
        if platform.system() == "Windows":
            os.startfile(str(path))
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])

    def temp_directory(self) -> Path:
        return Path(tempfile.gettempdir())

    def disk_usage(self, path: Path) -> shutil._ntuple_diskusage:
        return shutil.disk_usage(str(path))
