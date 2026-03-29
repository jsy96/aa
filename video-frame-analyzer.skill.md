# Video Frame Analyzer with Coze SDK

视频帧分析器 - 使用 Coze SDK 进行逐帧分析

## 功能

1. 从指定 URL 下载视频
2. 使用 ffmpeg 将视频按 1 秒 1 帧 的帧率切割
3. 输出图片以"关键帧"命名
4. 调用 Coze 多模态模型逐帧分析
5. 输出分析结果并按教程执行操作

## 使用方法

```bash
python skill.py <video_url> [output_dir]
```

### 参数说明
- `video_url`: 视频的 URL 地址
- `output_dir`: 输出目录（可选，默认为 `./output`）

## 依赖

- ffmpeg: 自动下载到 `./tools/ffmpeg`
- yt-dlp: 视频下载工具，自动下载到 `./tools`
- Python 库: 安装到 `./lib` 目录
- Coze SDK: 自动下载到 `./lib`

## 安装依赖

首次运行会自动安装所有依赖到工作区目录。
