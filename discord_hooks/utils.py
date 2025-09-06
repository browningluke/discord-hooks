import os
from pathlib import Path


def is_docker():
    env = os.getenv("IS_DOCKER")
    cgroup = Path("/proc/self/cgroup")
    return (
        env == "TRUE"
        or Path("/.dockerenv").is_file()
        or (cgroup.is_file() and "docker" in cgroup.read_text())
    )
