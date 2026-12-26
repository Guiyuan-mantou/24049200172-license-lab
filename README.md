# 课程资料整理工具（Course Materials Organizer）

将课程学习资料按“课程 / 日期”复制归档，帮助减少文件查找和整理成本。

## 项目状态

当前版本 **v0.1.0**，已可运行。支持按文件名识别课程与日期、预览整理结果、复制归档；暂不支持移动原文件、云端同步、OCR 识别或图形界面。

## 运行环境与获取方式

- 运行环境：Python 3.9 及以上。
- 依赖：仅使用 Python 标准库，无需安装第三方 Python 包。
- 获取方式：
  ```bash
  git clone https://github.com/Guiyuan-mantou/24049200172-license-lab.git
  cd 24049200172-license-lab
  ```
  也可以直接在 GitHub 仓库页面下载 ZIP 后解压。

## 使用说明

### 1. 准备资料

将需要整理的文件放在同一个目录，例如 `raw/`。文件名采用：

```text
<课程名>_<日期>_<说明>.<扩展名>
```

例如：

```text
数据结构_2026-12-26_第8章笔记.pdf
英语_20261225_听力练习.mp3
操作系统_2026-12-20_实验报告.docx
```

日期支持 `YYYY-MM-DD`、`YYYYMMDD`，也允许用点号分隔。课程名取文件名中第一个下划线之前的部分。

### 2. 预览整理结果

```bash
python organizer.py scan ./raw --destination ./organized
```

该命令只显示“源文件 → 目标位置”，不会创建或复制文件。

### 3. 先试运行，再正式整理

```bash
python organizer.py organize ./raw ./organized --dry-run
python organizer.py organize ./raw ./organized
```

目标目录结构示例：

```text
organized/
├── 数据结构/
│   └── 2026-12-26/
│       └── 数据结构_2026-12-26_第8章笔记.pdf
├── 英语/
│   └── 2026-12-25/
│       └── 英语_20261225_听力练习.mp3
└── _未分类/
    └── _未识别日期/
        └── 待整理资料.pdf
```

- 无法识别日期的文件会放入 `_未分类/_未识别日期/`，不会被删除。
- 目标位置已有同名文件时，会自动生成 `文件名 (1).扩展名`，不会覆盖原文件。
- 工具只复制文件，不移动或删除源文件。

### 4. 查看帮助

```bash
python organizer.py --help
python organizer.py organize --help
```

### 5. 运行测试

```bash
python -m unittest discover -s tests -t . -v
```

## 项目结构与依赖

```text
.
├── LICENSE
├── README.md
├── compliance-analysis.md
├── organizer.py
├── .gitignore
└── tests/
    ├── __init__.py
    └── test_organizer.py
```

- `organizer.py`：命令行入口、文件名解析、目录扫描和复制逻辑。
- `tests/test_organizer.py`：使用 Python 标准库 `unittest` 的单元测试。
- `compliance-analysis.md`：开放目标、候选许可证比较、最终 MIT 选择及陌生人测试。
- 依赖：Python 标准库；当前版本未引入第三方代码、图片、字体或数据。

## 如何贡献

欢迎通过 Issue 反馈问题和需求，通过 Pull Request 提交修复或改进：

1. 先搜索已有 Issue，避免重复。
2. Issue 中说明使用场景、输入文件名、预期结果和实际结果。
3. 修改代码时尽量补充对应测试，并保持 README 与实际行为一致。
4. 不要在 Issue 或仓库中上传账号密码、访问令牌、个人隐私或未授权资料。

## 许可证

本项目采用 [MIT License](LICENSE)。选择 MIT 的理由和许可证比较过程见 [compliance-analysis.md](compliance-analysis.md)。

当前版本未引入第三方素材；仅使用 Python 标准库，因此没有 `THIRD_PARTY_NOTICES.md`。
