from project.services.video_downloader import VideoDownloader


class Main:
  def __init__(self):
    self.test()
  
  def test(self):
    downloader = VideoDownloader(output_dir="data/video")
    downloader.download('https://www.youtube.com/shorts/2b9wX8TaII8')

if __name__ == '__main__':
  Main()