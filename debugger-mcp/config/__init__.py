import os
import random

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


def _random_directory() -> str:
    random_dir_name = os.path.join(
        "/workspace",
        "".join(
            [random.choice("abcdefghijklnmopqrstuvwxyz0123456789") for _ in range(16)]
        ),
    )

    os.makedirs(random_dir_name)
    return random_dir_name


workspace_dirname = _random_directory()


def normalize_project(project: str) -> str:
    project = project.strip().replace("\\", "/").rstrip("/")
    if not project:
        return ""
    return project.rsplit("/", 1)[-1].lower()


class LinuxKernelDebugMCPConfig(BaseSettings):
    project: str = ""
    workspace_dir: str = workspace_dirname  # os.getenv("WORKSPACE_DIR")
    image_name: str = ""


_config: Optional[LinuxKernelDebugMCPConfig] = None


def initialize_config(**kwargs):
    global _config

    trimed_kwargs = {k: v for k, v in kwargs.items() if v is not None}
    if "project" in trimed_kwargs:
        trimed_kwargs["project"] = normalize_project(trimed_kwargs["project"])
    _config = LinuxKernelDebugMCPConfig(**trimed_kwargs)


def update_config(**kwargs):
    global _config
    if _config is None:
        initialize_config(**kwargs)
        return

    current_config = _config.model_dump()
    updates = {k: v for k, v in kwargs.items() if v is not None}
    if "project" in updates:
        updates["project"] = normalize_project(updates["project"])
    current_config.update(updates)

    _config = LinuxKernelDebugMCPConfig(**current_config)


def get_config() -> LinuxKernelDebugMCPConfig:
    global _config
    if _config is None:
        raise RuntimeError("Config not initialized")
    return _config
