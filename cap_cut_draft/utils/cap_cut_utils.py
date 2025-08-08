#!/usr/bin/python
# -*- coding: UTF-8 -*-
from dataclasses import dataclass
from pathlib import Path

from cap_cut_draft import PublicConfig, PrivateConfig


@dataclass
class CapCutUtils:
    def __init__(self,
                 public_config: PublicConfig,
                 private_config: PrivateConfig):
        self.public_config = public_config
        self.private_config = private_config

    @staticmethod
    def ensure_directory_exists(directory_path: Path):
        if not directory_path.exists():
            directory_path.mkdir(parents=True, exist_ok=True)