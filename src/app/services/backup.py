import os
import subprocess
from datetime import datetime

from app.config import settings


def create_backup(filepath: str, password: str):
    config = settings.db_cfg
    filepath = '_'.join(filepath.split('.')[:-1])
    filepath = filepath + datetime.strftime(datetime.now(), "%d-%m-%Y_%H-%M-%S") + ".backup"

    command = [
        "pg_dump",
        "-h", config.host,
        "-p", str(config.port),
        "-U", "owner",
        "-d", config.name,
        "-F", "c",
        "-f", filepath,
        "-w",
    ]
    env = os.environ.copy()
    env["PGPASSWORD"] = password

    return subprocess.Popen(command, env=env)


def restore_backup(filepath: str, password: str):
    config = settings.db_cfg

    command = [
        "pg_restore",
        "-h", config.host,
        "-p", str(config.port),
        "-U", "owner",
        "-d", config.name,
        "--clean",
        "--if-exists",
        "--single-transaction",
        "-w",
        filepath,
    ]

    env = os.environ.copy()
    env["PGPASSWORD"] = password

    return subprocess.Popen(command, env=env)
