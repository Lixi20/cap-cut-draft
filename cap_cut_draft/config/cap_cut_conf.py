#!/usr/bin/python
# -*- coding: UTF-8 -*-
from happy_python.happy_config import HappyConfigBase


class PublicConfig(HappyConfigBase):
    def __init__(self):
        super().__init__()

        self.section = "main"
        self.mod_name = ""
        self.active = True
        self.debug = 3
        self.dry_run = False

        self.is_capcut_env = False
        self.draft_domain = ""
        self.port = 8080
        self.preview_router = ""
        self.is_upload_draft = False
        self.draft_save_path = ""
        self.is_compress = False


class PrivateConfig(HappyConfigBase):
    def __init__(self):
        super().__init__()

        self.section = "cap_cut_draft"

        self.oss_bucket_name = ""
        self.oss_access_key_id = ""
        self.oss_access_key_secret = ""
        self.oss_endpoint = ""

        self.mp4_oss_bucket_name = ""
        self.mp4_oss_access_key_id = ""
        self.mp4_oss_access_key_secret = ""
        self.mp4_oss_region = ""
        self.mp4_oss_endpoint = ""
