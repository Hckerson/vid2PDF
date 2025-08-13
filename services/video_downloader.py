from __future__ import annotations


import os
import ssl
import certifi
import logging
import contextlib
from typing import List
from yt_dlp import YoutubeDL
from project.logger import Logger

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class VideoDownloaderError(Exception):
    """Custom exception for video download failure"""


class VideoDownloader:
    """
    Downloads video from sites using the library youtube-dl
    Args:
        output_dir (str): Output directory for the downloaded video
        format (str): Format of the downloaded video
        verify_ssl (bool): Verify SSL certificate
        quiet (bool): Suppress output


        Example:
            >>> VideoDownloader(output_dir="path/to/download", format="mp4", verify_ssl=False, quiet=True)
    """

    def __init__(
        self,
        output_dir: str,
        format: str = "best",
        verify_ssl: bool = True,
        quiet: bool = True,
    ):
        self.output_dir = output_dir
        self.format = format
        self.verify_ssl = verify_ssl
        self.quiet = quiet
        os.makedirs(self.output_dir, exist_ok=True)
        logger.debug(f"Output directory ensured at {self.output_dir}")

    def hooks(self, d):
        # prints out the current download status
        if d["status"] == "downloading":
            print("Video is downloading..., please wait ")
        elif d["status"] == "finished":
            print("Video downloaded, now converting")
        else:
            print("Error. Video not downloaded")

    def _get_ssl_context(self) -> ssl.SSLContext:
        """
        Returns an ssl context, essentially disabling verificaiton
        """

        if self.verify_ssl:
            context = ssl.create_default_context(cafile=certifi.where())
            return context
        return ssl._create_unverified_context()

    def get_ydl_opts(self) -> dict:
        """
        Builds yt_dlp configuration options
        """
        return {
            "outtmpl": os.path.join(self.output_dir, "%(title)s.%(ext)s"),
            "format": "bestvideo+bestaudio/best",
            "quiet": self.quiet,
            "no_warnings": self.quiet,
            "logger": Logger(),
            "nocheckcertificate": not self.verify_ssl,
            "progress_hooks": [self.hooks],
            "merge_output_format": "mp4"
        }

    def download(self, url: str | List[str]) -> str:
        """
        Downloads a video from a url given

        Args:
          url (str): URL of the video
        Returns:
          Absolute path of the video downloaded
        """
        ssl_context = self._get_ssl_context()

        try:
            print(f"Starting download")
            with open(os.devnull, "w") as devnull, contextlib.redirect_stderr(
                devnull
            ), contextlib.redirect_stdout(devnull):

                with YoutubeDL(self.get_ydl_opts()) as ydl:
                    info_dict = ydl.extract_info(url)
                    filename = ydl.prepare_filename(info_dict)
                    
            abs_path = os.path.abspath(filename)
            logger.info(f"Video downloaded successfully at {abs_path} 📹")
            return abs_path

        except Exception as exc:
            logger.error(f"failed to download video from {url}: {exc}")
            raise VideoDownloaderError(f"failed to download video from {url}: {exc}")
