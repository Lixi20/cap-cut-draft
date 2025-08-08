#!/usr/bin/python
# -*- coding: UTF-8 -*-
import argparse
from pathlib import Path

from happy_python import HappyLog, HappyConfigParser

from cap_cut_draft import PublicConfig, PrivateConfig

conf_dir = Path(__file__).resolve().parent.parent.parent / "conf"
main_conf_file_path = str(conf_dir / "cap_cut.conf")

hlog = HappyLog.get_instance(log_ini=main_conf_file_path)


def init_config():
    """初始化配置"""
    public_config = PublicConfig()
    private_config = PrivateConfig()

    HappyConfigParser.load(main_conf_file_path, public_config)
    HappyConfigParser.load(main_conf_file_path, private_config)

    return public_config, private_config


def build_help(mode_name: str, description: str, config_file_path: str, version: str):
    parser = argparse.ArgumentParser(prog=mode_name,
                                     description=description,
                                     usage="%(prog)s -cvV")
    parser.add_argument("-c",
                        "--conf",
                        help="指定配置文件",
                        dest="conf_file",
                        type=str,
                        default=config_file_path)

    parser.add_argument("-v",
                        "--verbose",
                        help="显示详细信息",
                        dest="verbose",
                        action="store_true")

    parser.add_argument("-V",
                        "--version",
                        help="显示版本信息",
                        action="version",
                        version="CAP CUT DRAFT PYTHON SERVER VERSION: %(prog)s/v" + version)
    return parser
