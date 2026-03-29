# Video Frame Analyzer Skill

使用 Coze SDK 进行视频逐帧分析并执行教程操作的技能

## 功能特点

1. **视频下载**: 使用 yt-dlp 从各种视频平台下载视频
2. **帧提取**: 使用 ffmpeg 按指定帧率提取视频帧
3. **AI 分析**: 使用 Coze 多模态模型逐帧分析图片内容
4. **教程执行**: 根据分析结果执行相应的操作

## 目录结构

```
D:\cc\skills\aa\
├── skill.py                      # 主程序
├── video-frame-analyzer.skill.md # 技能说明
├── coze_config.json.template     # Coze 配置模板
├── README.md                     # 本文件
├── tools/                        # 工具目录 (自动创建)
│   ├── ffmpeg/                   # ffmpeg 二进制文件
│   └── yt-dlp                    # yt-dlp 可执行文件
├── lib/                          # Python 库目录 (自动创建)
│   ├── coze-sdk/                 # Coze SDK
│   ├── requests/                 # requests 库
│   └── pillow/                   # Pillow 库
└── output/                       # 输出目录 (自动创建)
    ├── video.mp4                 # 下载的视频
    ├── frames/                   # 提取的帧图片
    │   ├── 关键帧_0001.jpg
    │   ├── 关键帧_0002.jpg
    │   └── ...
    │   ├── 关键帧_0001_分析结果.txt
    │   ├── 关键帧_0002_分析结果.txt
    │   └── ...
```

## 安装步骤

### 1. 配置 Coze API

复制配置模板并填入你的 API Token:

```bash
cp coze_config.json.template coze_config.json
```

编辑 `coze_config.json`, 填入你的 Coze API Token 和 Bot ID:

```json
{
  "api_token": "你的Coze_API_Token",
  "bot_id": "你的Bot_ID"
}
```

或者设置环境变量:

```bash
export COZE_API_TOKEN="你的Coze_API_Token"
export COZE_BOT_ID="你的Bot_ID"
```

### 2. 运行程序

首次运行会自动安装所有依赖到工作区目录:

```bash
python skill.py <视频URL>
```

### 示例

```bash
# 分析 YouTube 视频
python skill.py "https://www.youtube.com/watch?v=VIDEO_ID"

# 指定输出目录
python skill.py "https://www.youtube.com/watch?v=VIDEO_ID" --output ./my_output

# 指定帧率 (每秒提取 2 帧)
python skill.py "https://www.youtube.com/watch?v=VIDEO_ID" --fps 2

# 重新安装依赖
python skill.py "https://www.youtube.com/watch?v=VIDEO_ID" --reinstall
```

## 支持的视频网站

yt-dlp 支持数百个视频网站，包括:

- YouTube
- Bilibili
- 抖音
- 快手
- Twitter/X
- Instagram
- 等等...

## 注意事项

1. **所有依赖都安装在项目目录下**, 不使用系统目录或虚拟环境
2. **首次运行会自动下载依赖**, 可能需要一些时间
3. **图片命名必须以"关键帧"开头**
4. **分析结果文件同样以"关键帧"开头**
5. 请确保你有足够的磁盘空间存储视频和提取的帧

## 安全提示

- `coze_config.json` 包含敏感信息, 请勿提交到版本控制
- 请将 `coze_config.json` 添加到 `.gitignore`
- API Token 应该通过环境变量管理, 不应硬编码在代码中
