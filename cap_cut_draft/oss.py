#!/usr/bin/python
# -*- coding: UTF-8 -*-
import oss2
from pathlib import Path
from typing import Union

from cap_cut_draft import PrivateConfig


def upload_to_oss(private_config: PrivateConfig, path: Union[str, Path]):
    # Convert to Path object if it's a string
    file_path = Path(path)

    # Create OSS client
    auth = oss2.Auth(private_config.oss_access_key_id, private_config.oss_access_key_secret)
    bucket = oss2.Bucket(auth, private_config.oss_endpoint, private_config.oss_bucket_name)

    # Upload file
    object_name = file_path.name
    bucket.put_object_from_file(object_name, file_path)

    # Generate signed URL (valid for 24 hours)
    url = bucket.sign_url('GET', object_name, 24 * 60 * 60)

    # Clean up temporary file
    file_path.unlink()

    return url


def upload_mp4_to_oss(private_config: PrivateConfig, path: Union[str, Path]):
    """Special method for uploading MP4 files, using custom domain and v4 signature"""
    # Convert to Path object if it's a string
    file_path = Path(path)

    # Directly use credentials from the configuration file
    auth = oss2.AuthV4(private_config.mp4_oss_access_key_id, private_config.mp4_oss_access_key_secret)

    # Create OSS client with custom domain
    bucket = oss2.Bucket(
        auth,
        private_config.mp4_oss_endpoint,
        private_config.mp4_oss_bucket_name,
        region=private_config.mp4_oss_region,
        is_cname=True
    )

    # Upload file
    object_name = file_path.name
    bucket.put_object_from_file(object_name, file_path)

    # Generate pre-signed URL (valid for 24 hours), set slash_safe to True to avoid path escaping
    url = bucket.sign_url('GET', object_name, 24 * 60 * 60, slash_safe=True)

    # Clean up temporary file
    file_path.unlink()

    return url
