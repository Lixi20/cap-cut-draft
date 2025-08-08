#!/usr/bin/python
# -*- coding: UTF-8 -*-
import subprocess
import time
from pathlib import Path

import requests
import shutil
from requests.exceptions import RequestException, Timeout

from cap_cut_draft.utils.log_utils import hlog


def download_video(video_url, draft_name, material_name):
    """
    Download video to specified directory
    :param video_url: Video URL
    :param draft_name: Draft name
    :param material_name: Material name
    :return: Local video path
    """
    # Ensure directory exists
    video_dir = f"{draft_name}/assets/video"
    Path(video_dir).mkdir(parents=True,exist_ok=True)

    # Generate local filename
    local_path = f"{video_dir}/{material_name}"
    
    # Check if file already exists
    if Path(local_path).exists():
        hlog.info(f"Video file already exists: {local_path}")
        return local_path
    
    try:
        # Use ffmpeg to download video
        command = [
            'ffmpeg',
            '-i', video_url,
            '-c', 'copy',  # Direct copy, no re-encoding
            local_path
        ]
        subprocess.run(command, check=True, capture_output=True)
        return local_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to download video: {e.stderr.decode('utf-8')}")

def download_image(image_url, draft_name, material_name):
    """
    Download image to specified directory, and convert to PNG format
    :param image_url: Image URL
    :param draft_name: Draft name
    :param material_name: Material name
    :return: Local image path
    """
    # Ensure directory exists
    image_dir = f"{draft_name}/assets/image"
    Path(image_dir).mkdir(parents=True,exist_ok=True)

    # Uniformly use png format
    local_path = f"{image_dir}/{material_name}"
    
    # Check if file already exists
    if Path(local_path).exists():
        hlog.info(f"Image file already exists: {local_path}")
        return local_path
    
    try:
        # Use ffmpeg to download and convert image to PNG format
        command = [
            'ffmpeg',
            '-headers', 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36\r\nReferer: https://www.163.com/\r\n',
            '-i', image_url,
            '-vf', 'format=rgba',  # Convert to RGBA format to support transparency
            '-frames:v', '1',      # Ensure only one frame is processed
            '-y',                  # Overwrite existing files
            local_path
        ]
        subprocess.run(command, check=True, capture_output=True)
        return local_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to download image: {e.stderr.decode('utf-8')}")

def download_audio(audio_url, draft_name, material_name):
    """
    Download audio and transcode to MP3 format to specified directory
    :param audio_url: Audio URL
    :param draft_name: Draft name
    :param material_name: Material name
    :return: Local audio path
    """
    # Ensure directory exists
    audio_dir = f"{draft_name}/assets/audio"
    Path(audio_dir).mkdir(parents=True,exist_ok=True)

    # Generate local filename (keep .mp3 extension)
    local_path = f"{audio_dir}/{material_name}"
    
    # Check if file already exists
    if Path(local_path).exists():
        hlog.info(f"Audio file already exists: {local_path}")
        return local_path
    
    try:
        # Use ffmpeg to download and transcode to MP3 (key modification: specify MP3 encoder)
        command = [
            'ffmpeg',
            '-i', audio_url,          # Input URL
            '-c:a', 'libmp3lame',     # Force encode audio stream to MP3
            '-q:a', '2',              # Set audio quality (0-9, 0 is best, 2 balances quality and file size)
            '-y',                     # Overwrite existing files (optional)
            local_path                # Output path
        ]
        subprocess.run(command, check=True, capture_output=True, text=True)
        return local_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to download audio:\n{e.stderr}")


def download_file(url: str, local_filename, max_retries=3, timeout=180):
    # 转换为 Path 对象
    url_path = Path(url)
    local_path = Path(local_filename)

    # 检查是否是本地文件路径
    if url_path.exists() and url_path.is_file():
        # 是本地文件，直接复制
        directory = local_path.parent

        # 创建目标目录（如果不存在）
        if directory and not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            hlog.info(f"Created directory: {directory}")

        hlog.info(f"Copying local file: {url} to {local_filename}")
        start_time = time.time()

        # 复制文件
        shutil.copy2(url_path, local_path)

        hlog.info(f"Copy completed in {time.time() - start_time:.2f} seconds")
        hlog.info(f"File saved as: {local_path.resolve()}")
        return True

    # 原有的下载逻辑
    # Extract directory part
    directory = local_path.parent

    retries = 0
    while retries < max_retries:
        try:
            if retries > 0:
                wait_time = 2 ** retries  # Exponential backoff strategy
                hlog.info(f"Retrying in {wait_time} seconds... (Attempt {retries + 1}/{max_retries})")
                time.sleep(wait_time)

            hlog.info(f"Downloading file: {local_filename}")
            start_time = time.time()

            # Create directory (if it doesn't exist)
            if directory and not directory.exists():
                directory.mkdir(parents=True, exist_ok=True)
                hlog.info(f"Created directory: {directory}")

            # Add headers
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36',
                'Referer': 'https://www.163.com/',  # 网易的Referer
                'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
            }

            with requests.get(url, stream=True, timeout=timeout, headers=headers) as response:
                response.raise_for_status()

                total_size = int(response.headers.get('content-length', 0))
                block_size = 1024

                with open(local_path, 'wb') as file:
                    bytes_written = 0
                    for chunk in response.iter_content(block_size):
                        if chunk:
                            file.write(chunk)
                            bytes_written += len(chunk)

                            if 0 < total_size <= bytes_written:
                                hlog.info(f"下载完成: {total_size / 1024:.2f}KB")

                if total_size > 0:
                    # print() # Original newline
                    pass
                hlog.info(f"Download completed in {time.time() - start_time:.2f} seconds")
                hlog.info(f"File saved as: {local_path.resolve()}")
                return True

        except Timeout:
            hlog.error(f"Download timed out after {timeout} seconds")
        except RequestException as e:
            hlog.error(f"Request failed: {e}")
        except Exception as e:
            hlog.error(f"Unexpected error during download: {e}")

        retries += 1

    hlog.error(f"Download failed after {max_retries} attempts for URL: {url}")
    return False