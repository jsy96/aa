#!/usr/bin/env python3
"""
视频帧分析器 - 使用 Coze SDK 进行逐帧分析

所有依赖都安装到工作区目录，不使用系统目录或虚拟环境
"""

import os
import sys
import subprocess
import json
import urllib.request
import zipfile
import shutil
import tarfile
from pathlib import Path
from typing import Optional

# 工作区根目录
WORKSPACE = Path(__file__).parent.absolute()
TOOLS_DIR = WORKSPACE / "tools"
LIB_DIR = WORKSPACE / "lib"
OUTPUT_DIR = WORKSPACE / "output"

# 添加本地 lib 到 Python 路径
if str(LIB_DIR) not in sys.path:
    sys.path.insert(0, str(LIB_DIR))

# 确保所有目录存在
TOOLS_DIR.mkdir(parents=True, exist_ok=True)
LIB_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class DependencyInstaller:
    """依赖安装器 - 所有依赖安装到工作区目录"""

    @staticmethod
    def install_pip_packages():
        """安装 Python 包到本地 lib 目录"""
        packages = [
            "coze-sdk",
            "requests",
            "pillow",
        ]

        for package in packages:
            print(f"安装 {package} 到本地目录...")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "--target", str(LIB_DIR),
                 "--upgrade", package],
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                print(f"警告: {package} 安装可能失败: {result.stderr}")
            else:
                print(f"✓ {package} 安装完成")

    @staticmethod
    def download_ffmpeg() -> str:
        """下载 ffmpeg 到 tools 目录"""
        ffmpeg_dir = TOOLS_DIR / "ffmpeg"
        ffmpeg_dir.mkdir(parents=True, exist_ok=True)

        ffmpeg_exe = ffmpeg_dir / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        if ffmpeg_exe.exists():
            print("✓ ffmpeg 已存在")
            return str(ffmpeg_exe)

        print("下载 ffmpeg...")

        if os.name == "nt":  # Windows
            url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            zip_path = TOOLS_DIR / "ffmpeg.zip"

            print(f"正在从 {url} 下载...")
            urllib.request.urlretrieve(url, zip_path)

            print("正在解压...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # 解压到临时目录
                temp_dir = TOOLS_DIR / "ffmpeg_temp"
                temp_dir.mkdir(exist_ok=True)
                zip_ref.extractall(temp_dir)

                # 找到 ffmpeg.exe 并移动到目标目录
                for root, dirs, files in os.walk(temp_dir):
                    if "ffmpeg.exe" in files:
                        src = Path(root) / "ffmpeg.exe"
                        shutil.move(str(src), str(ffmpeg_exe))
                        break

            # 清理临时文件
            shutil.rmtree(temp_dir, ignore_errors=True)
            zip_path.unlink()

        else:  # Linux/Mac
            url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz"
            tar_path = TOOLS_DIR / "ffmpeg.tar.xz"

            print(f"正在从 {url} 下载...")
            urllib.request.urlretrieve(url, tar_path)

            print("正在解压...")
            temp_dir = TOOLS_DIR / "ffmpeg_temp"
            temp_dir.mkdir(exist_ok=True)

            with tarfile.open(tar_path, 'r:xz') as tar_ref:
                tar_ref.extractall(temp_dir)

            # 找到 ffmpeg 并移动到目标目录
            for root, dirs, files in os.walk(temp_dir):
                if "ffmpeg" in files and os.access(Path(root) / "ffmpeg", os.X_OK):
                    src = Path(root) / "ffmpeg"
                    shutil.move(str(src), str(ffmpeg_exe))
                    ffmpeg_exe.chmod(0o755)  # 设置可执行权限
                    break

            # 清理临时文件
            shutil.rmtree(temp_dir, ignore_errors=True)
            tar_path.unlink()

        print(f"✓ ffmpeg 下载完成: {ffmpeg_exe}")
        return str(ffmpeg_exe)

    @staticmethod
    def download_yt_dlp() -> str:
        """下载 yt-dlp 到 tools 目录"""
        yt_dlp_path = TOOLS_DIR / "yt-dlp"
        if yt_dlp_path.exists():
            print("✓ yt-dlp 已存在")
            return str(yt_dlp_path)

        print("下载 yt-dlp...")

        if os.name == "nt":
            url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
            urllib.request.urlretrieve(url, str(yt_dlp_path))
        else:
            url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp"
            urllib.request.urlretrieve(url, str(yt_dlp_path))
            yt_dlp_path.chmod(0o755)  # 设置可执行权限

        print(f"✓ yt-dlp 下载完成: {yt_dlp_path}")
        return str(yt_dlp_path)

    @staticmethod
    def install_all() -> tuple[str, str]:
        """安装所有依赖"""
        print("=" * 50)
        print("开始安装依赖到工作区目录...")
        print("=" * 50)

        DependencyInstaller.install_pip_packages()
        ffmpeg_path = DependencyInstaller.download_ffmpeg()
        yt_dlp_path = DependencyInstaller.download_yt_dlp()

        print("=" * 50)
        print("✓ 所有依赖安装完成!")
        print("=" * 50)

        return ffmpeg_path, yt_dlp_path


class VideoDownloader:
    """视频下载器"""

    def __init__(self, yt_dlp_path: str):
        self.yt_dlp_path = yt_dlp_path

    def download(self, url: str, output_path: Optional[str] = None) -> str:
        """下载视频"""
        if output_path is None:
            output_path = str(OUTPUT_DIR / "video.mp4")

        print(f"正在下载视频: {url}")

        cmd = [
            self.yt_dlp_path,
            "-f", "best",
            "-o", output_path,
            "--no-playlist",
            url
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"视频下载失败: {result.stderr}")

        # 查找实际下载的文件（yt-dlp 可能会修改文件名）
        if not os.path.exists(output_path):
            # 查找目录中的视频文件
            video_files = list(OUTPUT_DIR.glob("*.mp4")) + list(OUTPUT_DIR.glob("*.webm")) + list(OUTPUT_DIR.glob("*.mkv"))
            if video_files:
                output_path = str(max(video_files, key=os.path.getctime))

        print(f"✓ 视频下载完成: {output_path}")
        return output_path


class VideoFrameExtractor:
    """视频帧提取器"""

    def __init__(self, ffmpeg_path: str):
        self.ffmpeg_path = ffmpeg_path

    def extract_frames(self, video_path: str, output_dir: Optional[str] = None, fps: int = 1) -> list[str]:
        """提取视频帧"""
        if output_dir is None:
            output_dir = str(OUTPUT_DIR / "frames")

        Path(output_dir).mkdir(parents=True, exist_ok=True)

        print(f"正在提取视频帧 (1秒 = {fps}帧)...")

        output_pattern = os.path.join(output_dir, "关键帧_%04d.jpg")

        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-vf", f"fps={fps}",
            "-q:v", "2",
            "-y",  # 覆盖已存在的文件
            output_pattern
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"帧提取失败: {result.stderr}")

        # 获取生成的文件列表
        frames = sorted(Path(output_dir).glob("关键帧_*.jpg"))
        print(f"✓ 提取完成，共 {len(frames)} 帧")

        return [str(f) for f in frames]


class CozeAnalyzer:
    """Coze 多模态分析器"""

    def __init__(self):
        try:
            from coze import Coze
            self.Coze = Coze
        except ImportError:
            raise ImportError("Coze SDK 未安装，请运行依赖安装")

        # 从环境变量或配置文件读取 API Token
        self.api_token = os.environ.get("COZE_API_TOKEN")
        self.bot_id = os.environ.get("COZE_BOT_ID")

        if not self.api_token or not self.bot_id:
            config_file = WORKSPACE / "coze_config.json"
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    if not self.api_token:
                        self.api_token = config.get("api_token")
                    if not self.bot_id:
                        self.bot_id = config.get("bot_id")

        if not self.api_token:
            raise ValueError(
                "请设置 COZE_API_TOKEN 环境变量或在 coze_config.json 中配置 api_token\n"
                "coze_config.json 格式: {\"api_token\": \"your_token_here\", \"bot_id\": \"your_bot_id\"}"
            )

        if not self.bot_id:
            print("警告: 未设置 COZE_BOT_ID，将使用默认配置")

    def analyze_frame(self, frame_path: str, frame_number: int) -> str:
        """分析单帧图像"""
        print(f"正在分析第 {frame_number} 帧...")

        try:
            from coze import Coze

            client = Coze(
                auth_token=self.api_token,
                base_url="https://api.coze.cn"
            )

            # 尝试使用文件上传方式
            prompt = "请分析这张图片中的内容，如果是教程步骤，请详细描述需要执行的操作。"

            # 根据实际 Coze SDK API 调整
            # 这里使用通用方式，可能需要根据实际 SDK 版本调整
            try:
                # 方式1: 使用 chat 流式 API
                response = client.chat.stream(
                    bot_id=self.bot_id,
                    additional_messages=[
                        {
                            "role": "user",
                            "content": prompt,
                            "content_type": "object",
                            "file": frame_path
                        }
                    ]
                )

                result = ""
                for event in response:
                    if hasattr(event, 'data') and hasattr(event.data, 'content'):
                        result += event.data.content

            except Exception as stream_error:
                print(f"流式 API 调用失败，尝试使用普通 API: {stream_error}")

                # 方式2: 使用普通 chat API
                response = client.chat.chat(
                    bot_id=self.bot_id,
                    query=prompt
                )

                result = str(response)

        except Exception as e:
            print(f"警告: Coze API 调用失败: {e}")
            result = f"分析失败: {str(e)}"

        # 保存分析结果
        output_path = Path(frame_path).parent / f"关键帧_{frame_number:04d}_分析结果.txt"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(result)

        print(f"✓ 第 {frame_number} 帧分析完成")

        return result

    def analyze_all_frames(self, frame_paths: list[str]) -> list:
        """分析所有帧"""
        results = []

        for i, frame_path in enumerate(frame_paths, 1):
            result = self.analyze_frame(frame_path, i)
            results.append({
                "frame_number": i,
                "frame_path": frame_path,
                "analysis": result
            })

        return results


class TutorialExecutor:
    """教程执行器 - 读取分析结果并执行操作"""

    @staticmethod
    def execute_from_analysis(analysis_results: list):
        """根据分析结果执行操作"""
        print("\n" + "=" * 50)
        print("开始执行教程中的操作...")
        print("=" * 50 + "\n")

        for result in analysis_results:
            frame_num = result["frame_number"]
            analysis = result["analysis"]

            print(f"\n【第 {frame_num} 帧的分析结果】")
            print("-" * 50)
            print(analysis)
            print("-" * 50)

            # 询问用户是否继续
            try:
                response = input(f"\n是否按第 {frame_num} 帧的指示继续执行? (y/n/s=跳过): ").strip().lower()

                if response == 's':
                    print("跳过此步骤")
                    continue
                elif response == 'n':
                    print("停止执行")
                    break

                # TODO: 根据分析结果执行实际操作
                # 这里可以根据需求添加具体的执行逻辑

            except (EOFError, KeyboardInterrupt):
                print("\n用户中断执行")
                break

        print("\n" + "=" * 50)
        print("教程执行完成!")
        print("=" * 50)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(
        description="视频帧分析器 - 使用 Coze SDK 进行逐帧分析",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python skill.py "https://www.youtube.com/watch?v=VIDEO_ID"
  python skill.py "https://www.bilibili.com/video/BV..." --output ./my_output
  python skill.py "VIDEO_URL" --fps 2
  python skill.py "VIDEO_URL" --analyze-only  # 仅分析，不执行
        """
    )

    parser.add_argument("video_url", help="视频 URL 地址")
    parser.add_argument("--output", "-o", default=str(OUTPUT_DIR), help="输出目录")
    parser.add_argument("--fps", type=int, default=1, help="每秒提取帧数 (默认: 1)")
    parser.add_argument("--analyze-only", action="store_true", help="仅分析，不执行教程")
    parser.add_argument("--skip-download", action="store_true", help="跳过下载，使用已有的视频")
    parser.add_argument("--skip-extract", action="store_true", help="跳过提取，使用已有的帧")
    parser.add_argument("--video", help="指定本地视频文件路径")

    args = parser.parse_args()

    # 设置输出目录
    global OUTPUT_DIR
    OUTPUT_DIR = Path(args.output)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 安装依赖
    ffmpeg_path, yt_dlp_path = DependencyInstaller.install_all()

    video_path = None

    # 下载或使用已有视频
    if args.skip_download and args.video:
        video_path = args.video
    elif not args.skip_download:
        downloader = VideoDownloader(yt_dlp_path)
        video_path = downloader.download(args.video_url, str(OUTPUT_DIR / "video.mp4"))

    # 提取帧
    frame_paths = []
    if not args.skip_extract and video_path:
        extractor = VideoFrameExtractor(ffmpeg_path)
        frame_paths = extractor.extract_frames(video_path, str(OUTPUT_DIR / "frames"), args.fps)
    elif args.skip_extract:
        # 使用已有的帧
        frames_dir = OUTPUT_DIR / "frames"
        if frames_dir.exists():
            frame_paths = [str(f) for f in sorted(frames_dir.glob("关键帧_*.jpg"))]

    if not frame_paths:
        print("错误: 没有可分析的帧")
        return

    # 分析帧
    analyzer = CozeAnalyzer()
    analysis_results = analyzer.analyze_all_frames(frame_paths)

    # 执行教程
    if not args.analyze_only:
        TutorialExecutor.execute_from_analysis(analysis_results)


if __name__ == "__main__":
    main()
