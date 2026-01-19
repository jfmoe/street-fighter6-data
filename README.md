# SF6 Wiki HTML to Markdown Converter

这是一个通用的 Python 脚本，用于将 Street Fighter 6 Wiki (SuperCombo Wiki) 的 HTML 页面转换为格式整洁的 Markdown 文档。

它专门针对 Wiki 的复杂结构进行了优化，包括处理复杂的帧数据表格（支持跨行/跨列）、Tab标签页、招式数据块以及连招表等。

## ✨ 主要特性

- **智能表格解析**: 完美支持 `rowspan` 和 `colspan`，确保复杂表格（如帧数据表）在 Markdown 中正确对齐。
- **组件支持**: 自动转换 Wiki 特有的 UI 组件，如 Tabber（选项卡）、MoveData（招式数据卡片）和 ComboTable（连招表）。
- **格式清理**: 自动去除 HTML 排版产生的多余空白、无用链接和系统隐藏元素。
- **批量处理**: 支持一键转换目录下所有 HTML 文件。

## 🛠️ 环境要求

- Python 3.6 或更高版本
- `beautifulsoup4` 库

## 🚀 快速开始

### 1. 环境配置

建议创建一个虚拟环境来运行此脚本：

```bash
# 创建虚拟环境 (仅需执行一次)
python3 -m venv venv

# 激活虚拟环境
# macOS / Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 安装依赖
pip install beautifulsoup4
```

### 2. 运行脚本

**转换当前目录下所有 HTML 文件：**

```bash
python universal_html_to_md.py
```

默认情况下，转换后的 Markdown 文件将保存在 `markdown/` 子目录中。

**转换指定的 HTML 文件：**

```bash
python universal_html_to_md.py mai_strategy.html
```

**指定输出目录：**

```bash
python universal_html_to_md.py -o ./my_docs
```

## 📖 详细用法

`universal_html_to_md.py` 支持以下命令行参数：

```text
usage: universal_html_to_md.py [-h] [-o OUTPUT] [-v] [files ...]

Universal HTML to Markdown Converter for SF6 Wiki Pages

positional arguments:
  files                 要转换的 HTML 文件列表 (默认: 当前目录下所有 .html 文件)

options:
  -h, --help            显示帮助信息
  -o OUTPUT, --output OUTPUT
                        指定输出目录 (默认: ./markdown)
  -v, --verbose         显示详细输出信息
```

### 示例

1.  **转换两个特定文件并保存到 `docs` 目录：**

    ```bash
    python universal_html_to_md.py game_gamedata.html mai_combos.html -o docs
    ```

2.  **查看详细转换日志（用于调试）：**
    ```bash
    python universal_html_to_md.py -v
    ```

## 🔧 常见问题

**Q: 运行报错 `ModuleNotFoundError: No module named 'bs4'`**
A: 你没有安装 `beautifulsoup4` 库。请按照[环境配置](#1-环境配置)部分的说明安装依赖。如果你已经安装了但仍报错，请检查是否激活了正确的虚拟环境（venv）。

**Q: 表格看起来很宽，需要水平滚动**
A: 这是正常的。Markdown 标准表格不支持单元格内换行。为了保持数据的完整性和对齐，脚本会将多行内容合并为单行显示。

**Q: 某些部分显示 `(to-do)`**
A: 这表示源 HTML 页面中该部分内容本身就是空的或标记为待办，脚本会忠实保留这些标记。
