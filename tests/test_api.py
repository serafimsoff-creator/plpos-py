from plpos.api import GitHubAPI, OSAPI
from pathlib import Path


def test_github_raw_url():
    api = GitHubAPI("serafimsoff-creator", "plpos-py")
    assert api.raw_url("plpos/apps.py") == "https://raw.githubusercontent.com/serafimsoff-creator/plpos-py/main/plpos/apps.py"


def test_os_api_home():
    assert OSAPI().home() == Path.home()
