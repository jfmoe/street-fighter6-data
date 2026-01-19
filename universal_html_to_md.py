#!/usr/bin/env python3
"""
Universal HTML to Markdown Converter for Street Fighter 6 Wiki Pages

通用 HTML 转 Markdown 转换脚本，支持所有 SF6 Wiki 页面结构，包括：
- 基本 HTML 元素（标题、段落、列表、表格等）
- Tabber 选项卡容器
- MoveData 容器（招式数据）
- ComboTable 表格（连招表）
- TheoryBox 理论框
- Collapsible 折叠内容
- 各种特殊 CSS 类

用法：
    python universal_html_to_md.py                # 转换所有 HTML 文件
    python universal_html_to_md.py file.html      # 转换指定文件
    python universal_html_to_md.py --output dir   # 指定输出目录
"""

import re
import argparse
from bs4 import BeautifulSoup, NavigableString
from pathlib import Path
from typing import Optional, List, Tuple


class UniversalHTMLConverter:
    """通用 HTML 到 Markdown 转换器"""
    
    # 要跳过的 CSS 类
    SKIP_CLASSES = [
        'mw-editsection', 'citizen-section-indicator', 'toc', 'mw-jump-link',
        'citizen-toc', 'noprint', 'navbox', 'mbox', 'sistersitebox',
        'citizen-overflow-nav', 'citizen-overflow-navButton',
        'citizen-menu', 'citizen-dropdown'
    ]
    
    # 颜色映射
    TEXT_COLORS = {
        'text-color--1': '#33d9ff', # Light Blue
        'text-color--2': '#f0e83e', # Yellow
        'text-color--3': '#ff5656', # Red
        'text-color--4': '#2ad35d', # Green
        'text-color--5': '#8d00a3', # Purple
        'text-color--6': '#00bed0', # Cyan
        'text-color--7': '#7dffff', # Pale Blue (Light)
        'text-color--8': '#ffff01', # Bright Yellow (Medium)
        'text-color--9': '#ff9899', # Pink/Red (Heavy)
        'text-color--10': '#ee44e0', # Magenta
        'text-color--11': '#ee6da8', # Pink
        'text-color--12': '#fa6d0d', # Orange
    }
    
    # 要跳过的标签
    SKIP_TAGS = ['script', 'style', 'noscript', 'link', 'meta']
    
    def __init__(self, html_path: str):
        """初始化转换器"""
        self.html_path = html_path
        with open(html_path, 'r', encoding='utf-8') as f:
            self.soup = BeautifulSoup(f.read(), 'html.parser')
            
        # 预先清理不需要的标签，防止 get_text() 获取到 CSS 或脚本内容
        for tag in self.SKIP_TAGS:
            for element in self.soup.find_all(tag):
                element.decompose()
    
    def convert(self) -> str:
        """主转换方法"""
        # 获取标题
        title = self._get_title()
        
        # 找到主要内容区域
        content_div = self.soup.find('div', class_='mw-parser-output')
        if not content_div:
            content_div = self.soup.find('div', id='mw-content-text')
        
        if not content_div:
            return f"# {title}\n\nContent could not be extracted.\n"
        
        # 转换内容
        markdown_parts = [f"# {title}\n"]
        
        for child in content_div.children:
            if hasattr(child, 'name') and child.name:
                md = self._convert_element(child)
                if md and md.strip():
                    markdown_parts.append(md)
        
        markdown = '\n'.join(markdown_parts)
        return self._clean_markdown(markdown)
    
    def _get_title(self) -> str:
        """获取页面标题"""
        title_tag = self.soup.find('title')
        if title_tag:
            title = title_tag.get_text()
            # 清理标题
            title = re.sub(r'\s*-\s*SuperCombo Wiki$', '', title)
            title = re.sub(r'^Street_Fighter_6/', '', title)
            title = re.sub(r'^Street Fighter 6/', '', title)
            return title.strip()
        
        # 尝试从 H1 获取标题
        h1 = self.soup.find('h1')
        if h1:
            return self._clean_text(h1.get_text())
        
        return "Untitled"
    
    def _should_skip_element(self, element) -> bool:
        """检查是否应该跳过此元素"""
        if not hasattr(element, 'name') or element.name is None:
            return False
        
        if element.name in self.SKIP_TAGS:
            return True
        
        if hasattr(element, 'get') and element.get('class'):
            classes = element.get('class', [])
            for skip_class in self.SKIP_CLASSES:
                if any(skip_class in c for c in classes):
                    return True
        
        return False
    
    def _convert_element(self, element, level: int = 0) -> str:
        """转换单个元素"""
        # 处理文本节点
        if not hasattr(element, 'name') or element.name is None:
            text = str(element).strip()
            return text if text else ""
        
        # 跳过无用元素
        if self._should_skip_element(element):
            return ""
        
        # 根据元素类型处理
        name = element.name
        
        # 标题
        if name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            return self._convert_heading(element)
        
        # 段落
        if name == 'p':
            return self._convert_paragraph(element)
        
        # 换行和分隔线
        if name == 'br':
            return "\n"
        if name == 'hr':
            return "\n---\n"
        
        # 列表
        if name in ['ul', 'ol']:
            return self._convert_list(element)
        
        # 表格
        if name == 'table':
            return self._convert_table(element)
        
        # div 元素（可能包含特殊结构）
        if name == 'div':
            return self._convert_div(element)

        # 段落
        if name == 'p':
            return self._convert_paragraph(element)
        
        # 引用块
        if name == 'blockquote':
            text = self._process_inline(element)
            if text.strip():
                lines = text.strip().split('\n')
                quoted = '\n'.join(f"> {line}" for line in lines)
                return f"\n{quoted}\n"
            return ""
        
        # 预格式化文本
        if name == 'pre':
            text = element.get_text()
            return f"\n```\n{text}\n```\n"
        
        # 代码
        if name == 'code':
            text = element.get_text()
            return f"`{text}`"
        
        # 图片
        if name == 'img':
            return self._convert_image(element)
        
        # 链接
        if name == 'a':
            return self._convert_link(element)
        
        # 容器元素
        if name == 'figure':
            return self._convert_figure(element)
            
        if name in ['section', 'article', 'figcaption', 'nav', 'main', 'aside', 'header', 'footer']:
            return self._convert_container(element)
            
        if name == 'span':
             return self._convert_span(element)
        
        # 格式化标签
        if name in ['strong', 'b']:
            # 使用 _convert_container 处理子元素，以保留内部格式（如颜色 span）
            text = self._convert_container(element)
            if not text.strip():
                return ""
            
            # 处理尾随空格，避免 **Text ** 导致渲染问题
            suffix = " " if text.endswith(" ") else ""
            return f"**{text.strip()}**{suffix}"
        
        if name in ['em', 'i']:
            text = self._clean_text(element.get_text())
            return f"*{text}*" if text else ""
        
        # 默认处理：作为容器处理
        return self._convert_container(element)
    
    def _convert_heading(self, element) -> str:
        """转换标题"""
        level = int(element.name[1])
        
        # 获取标题文本，排除隐藏元素和编辑按钮
        text_parts = []
        for child in element.children:
            if isinstance(child, NavigableString):
                # 文本节点直接添加
                text_parts.append(str(child))
            elif hasattr(child, 'name') and child.name:
                # 跳过隐藏的 font 元素
                if child.name == 'font':
                    style = child.get('style', '') or ''
                    if 'hidden' in style or 'display:none' in style.replace(' ', ''):
                        continue
                # 跳过编辑按钮
                classes = child.get('class', []) or []
                if child.name == 'span' and 'mw-editsection' in classes:
                    continue
                # 跳过 citizen 辅助元素
                if classes and any('citizen' in c for c in classes):
                    continue
                text_parts.append(child.get_text())
            else:
                text_parts.append(str(child))
        
        text = self._clean_text(''.join(text_parts))
        # 移除末尾的 "edit" 文本
        text = re.sub(r'\s*edit\s*$', '', text, flags=re.IGNORECASE)
        
        if text:
            return f"\n{'#' * level} {text}\n"
        return ""
    
    def _convert_paragraph(self, element) -> str:
        """转换段落"""
        # 跳过空段落
        if 'mw-empty-elt' in element.get('class', []):
            return ""
        
        text = self._process_inline(element)
        text = self._normalize_whitespace(text)
        
        if text.strip():
            return f"\n{text}\n"
        return ""
    
    def _convert_list(self, element, indent: int = 0) -> str:
        """转换列表"""
        items = []
        prefix_base = "  " * indent
        
        for i, li in enumerate(element.find_all('li', recursive=False)):
            if element.name == 'ol':
                prefix = f"{prefix_base}{i + 1}. "
            else:
                prefix = f"{prefix_base}- "
            
            # 分离内联内容和嵌套列表，避免双重处理
            inline_content = []
            nested_lists = []
            
            for child in li.children:
                if child.name in ['ul', 'ol']:
                    nested_lists.append(child)
                else:
                    inline_content.append(child)
            
            # 处理内联内容
            item_text_parts = []
            for child in inline_content:
                if isinstance(child, NavigableString):
                    text = str(child)
                    if text.strip():
                        item_text_parts.append(self._clean_text(text))
                else:
                    # 使用 _convert_element 处理子元素，以保留 span 样式和其他格式
                    part = self._convert_element(child)
                    if part:
                        item_text_parts.append(part)
            
            item_text = " ".join(item_text_parts)
            item_text = self._normalize_whitespace(item_text)
            
            if item_text.strip():
                items.append(f"{prefix}{item_text.strip()}")
            
            # 处理嵌套列表
            for nested in nested_lists:
                nested_md = self._convert_list(nested, indent + 1)
                if nested_md.strip():
                    # 只移除前后的换行符，保留缩进（前导空格）
                    items.append(nested_md.strip('\n'))
        
        if items:
            return "\n" + "\n".join(items) + "\n"
        return ""
    
    def _convert_table(self, element) -> str:
        """转换表格为 Markdown"""
        classes = element.get('class', [])
        
        # 检查是否是布局表格
        is_layout_table = False
        is_layout_table = False
        
        if 'wikitable' not in classes:
            # check 1: 包含嵌套表格
            nested_tables = element.find_all('table', recursive=False)
            tbody = element.find('tbody')
            if tbody:
                nested_tables.extend(tbody.find_all('table', recursive=False))
            for td in element.find_all('td', recursive=True):
                if td.find('table', recursive=False):
                    nested_tables.append(td.find('table', recursive=False))
            
            if nested_tables:
                is_layout_table = True
            
            # check 2: 行数很少且包含大量文本/块级元素
            if not is_layout_table:
                rows = element.find_all('tr')
                if len(rows) <= 3:  # 只有几行
                    has_blocks = False
                    for td in element.find_all('td'):
                        if td.find(['p', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'div']):
                            has_blocks = True
                            break
                    if has_blocks:
                        is_layout_table = True

        if is_layout_table:
            return self._convert_layout_table(element)
        
        # 使用 Grid 解析逻辑处理 rowspan/colspan
        rows = self._parse_table_to_grid(element)
        
        if not rows:
            return ""
        
        # 构建 Markdown 表格
        lines = []
        
        # 确保每行长度一致 (使用 Grid 解析后应该已经一致，但再次检查)
        max_cols = max(len(r) for r in rows) if rows else 0
        
        for i, row in enumerate(rows):
            # 补齐列
            while len(row) < max_cols:
                row.append('')
            
            # 转义单元格中的管道符号
            escaped_row = [cell.replace('|', '\\|') for cell in row]
            line = "| " + " | ".join(escaped_row) + " |"
            lines.append(line)
            
            # 在第一行后添加分隔符
            if i == 0:
                separator = "| " + " | ".join(['---'] * max_cols) + " |"
                lines.append(separator)
        
        return "\n" + "\n".join(lines) + "\n"

    def _parse_table_to_grid(self, table_element) -> List[List[str]]:
        """将 HTML 表格解析为 2D 网格，处理 rowspan 和 colspan"""
        # 获取所有行，包括 thead 和 tbody 中的
        rows = []
        thead = table_element.find('thead')
        if thead:
            rows.extend(thead.find_all('tr'))
        
        tbodies = table_element.find_all('tbody')
        if tbodies:
            for tbody in tbodies:
                rows.extend(tbody.find_all('tr'))
        else:
            # 如果没有 tbody，且没有 processed (防止重复添加 thead 行如果不幸被包含)
            # find_all 'tr' recursive=False 可能漏掉 tbody 内的，或者包含 thead 内的
            # 这里简单起见，如果已经有了就不加了，或者只搜索 direct children or tbody children
            pass
        
        # 如果上面没找到任何 rows (例如只有 direct tr)
        if not rows:
            rows = table_element.find_all('tr')

        if not rows:
            return []

        # (row_index, col_index) -> content
        grid_map = {} 
        max_rows = len(rows)
        max_cols = 0
        
        # 记录已被 rowspan/colspan 占用的单元格
        occupied = set()
        
        for r, tr in enumerate(rows):
            cells = tr.find_all(['td', 'th'], recursive=False)
            cell_idx = 0
            current_col = 0
            
            # 如果这一行本身就是空的（没有 td/th），虽然循环 rows 有，但 cells 为空
            # 这种情况下我们需要确保行存在（可能不需要，视 Markdown 表格要求）
            
            while cell_idx < len(cells):
                # 跳过被占用的列
                while (r, current_col) in occupied:
                    current_col += 1
                
                cell = cells[cell_idx]
                
                # 获取跨度
                try:
                    rowspan = int(cell.get('rowspan', 1))
                except ValueError:
                    rowspan = 1
                
                try:
                    colspan = int(cell.get('colspan', 1))
                except ValueError:
                    colspan = 1
                
                # 获取内容
                content = self._process_cell_content(cell)
                
                # 填充网格
                for i in range(rowspan):
                    for j in range(colspan):
                        target_r = r + i
                        target_c = current_col + j
                        occupied.add((target_r, target_c))
                        
                        # 对于 Markdown，我们需要在每个跨越的单元格中都有内容
                        # 通常简单地重复内容即可保持对齐
                        grid_map[(target_r, target_c)] = content
                        
                        max_cols = max(max_cols, target_c + 1)
                
                cell_idx += 1
                current_col += colspan # 推进当前列索引
        
        # 转换回列表
        result = []
        for r in range(max_rows):
            row_data = []
            for c in range(max_cols):
                row_data.append(grid_map.get((r, c), ""))
            result.append(row_data)
        
        # 移除完全为空的行（可选，但有时候 HTML 表格会有空行）
        final_result = [row for row in result if any(cell.strip() for cell in row)]
        
        return final_result

    def _process_cell_content(self, cell) -> str:
        """处理单元格内容"""
        # 检查嵌套表格
        nested_tables = cell.find_all('table')
        if nested_tables:
            cell_text = self._flatten_nested_tables(cell)
        else:
            cell_text = self._process_inline(cell)
        
        cell_text = self._clean_text(cell_text)
        # 将多行文本合并为单行 (Markdown 表格不支持换行)
        cell_text = cell_text.replace('\n', ' ')
        return cell_text

    def _layout_table_to_text(self, table) -> str:
        """将嵌套的布局表格转换为文本格式"""
        rows_text = []
        for tr in table.find_all('tr'):
            cells = []
            for cell in tr.find_all(['td', 'th']):
                text = cell.get_text().strip()
                if text:
                    cells.append(text)
            if cells:
                rows_text.append(' '.join(cells))
        return ' / '.join(rows_text) if rows_text else ""
    
    def _convert_layout_table(self, element) -> str:
        """转换布局表格（包含嵌套表格的表格）为可读文本格式"""
        parts = []
        
        # 查找所有直接的嵌套表格
        for tr in element.find_all('tr', recursive=False):
            if tr.parent != element:
                # 跳过不是直接子元素的 tr
                tbody = element.find('tbody')
                if tbody and tr.parent != tbody:
                    continue
            
            for td in tr.find_all(['td', 'th'], recursive=False):
                nested_tables = td.find_all('table', recursive=False)
                if nested_tables:
                    for table in nested_tables:
                        table_content = self._layout_table_to_text(table)
                        if table_content:
                            parts.append(table_content)
                else:
                    text = td.get_text().strip()
                    if text and text not in ['=', ' = ']:
                        parts.append(text)
        
        # 处理 tbody 内的行
        tbody = element.find('tbody')
        if tbody:
            for tr in tbody.find_all('tr', recursive=False):
                for td in tr.find_all(['td', 'th'], recursive=False):
                    nested_tables = td.find_all('table', recursive=False)
                    if nested_tables:
                        for table in nested_tables:
                            table_content = self._layout_table_to_text(table)
                            if table_content:
                                parts.append(table_content)
                    else:
                        # 对于布局表格，保留块级结构
                        cell_content = self._convert_container(td)
                        if cell_content.strip():
                             parts.append(cell_content.strip())
        
        if parts:
            return "\n" + " = ".join(parts) + "\n"
        return ""
    
    def _convert_combo_table(self, element) -> str:
        """转换连招表格"""
        # 直接使用通用的表格转换逻辑，它已经足够强大
        return self._convert_table(element)
    
    def _default_table_convert(self, element) -> str:
        """已废弃：重定向到主表格转换方法"""
        return self._convert_table(element)
    
    def _flatten_nested_tables(self, element) -> str:
        """将嵌套表格的内容扁平化为纯文本"""
        parts = []
        
        for child in element.children:
            if isinstance(child, NavigableString):
                text = str(child).strip()
                if text:
                    parts.append(text)
            elif child.name == 'table':
                # 提取嵌套表格的文本内容
                table_parts = []
                for tr in child.find_all('tr'):
                    row_cells = []
                    for cell in tr.find_all(['td', 'th']):
                        cell_text = cell.get_text().strip()
                        # 只有非空单元格才添加
                        if cell_text:
                            row_cells.append(cell_text)
                    if row_cells:
                        table_parts.append(' '.join(row_cells))
                if table_parts:
                    parts.append(' / '.join(table_parts))
            elif hasattr(child, 'get_text'):
                text = child.get_text().strip()
                if text:
                    parts.append(text)
        
        # 使用 join 之前过滤空字符串
        cleaned_parts = [p for p in parts if p.strip()]
        return ' '.join(cleaned_parts)
    
    def _convert_div(self, element) -> str:
        """转换 div 元素"""
        classes = element.get('class', [])
        
        # Tabber 容器
        if 'tabber' in classes:
            return self._convert_tabber(element)
        
        # MoveData 容器
        if 'movedata-container' in classes:
            return self._convert_movedata(element)
        
        # TheoryBox 容器
        if 'TheoryBoxContainer' in classes:
            return self._convert_theorybox(element)
        
        # Collapsible 折叠内容
        if 'mw-collapsible' in classes:
            return self._convert_collapsible(element)
        
        # 标题容器
        if 'mw-heading' in classes:
            heading = element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            if heading:
                return self._convert_heading(heading)
        
        # Overflow wrapper（滚动容器）
        if 'citizen-overflow-wrapper' in classes:
            return self._convert_container(element)
        
        # 普通 div
        return self._convert_container(element)
    
    def _convert_tabber(self, element) -> str:
        """转换 Tabber 选项卡"""
        result = []
        
        # 提取选项卡标签
        tabs_nav = element.find('nav', class_='tabber__tabs')
        tab_titles = []
        if tabs_nav:
            for tab in tabs_nav.find_all('a', class_='tabber__tab'):
                tab_titles.append(tab.get_text().strip())
        
        # 提取选项卡面板内容
        section = element.find('section', class_='tabber__section')
        if section:
            panels = section.find_all('article', class_='tabber__panel')
            for i, panel in enumerate(panels):
                # 添加选项卡标题（作为子标题）
                title = tab_titles[i] if i < len(tab_titles) else f"Tab {i+1}"
                result.append(f"\n#### {title}\n")
                
                # 转换面板内容
                panel_content = self._convert_container(panel)
                if panel_content.strip():
                    result.append(panel_content)
        
        return '\n'.join(result)
    
    def _convert_movedata(self, element) -> str:
        """转换 MoveData 容器"""
        result = []
        
        # 提取招式名称
        name_container = element.find('div', class_='movedata-flex-image-container')
        move_name = ""
        move_type = ""
        
        if name_container:
            # 主要名称
            big = name_container.find('big')
            if big:
                move_name = big.get_text().strip()
            
            # 副名称/类型
            small = name_container.find('small')
            if small and small.get_text().strip():
                move_type = small.get_text().strip()
        
        # 构建标题行
        if move_name:
            title_parts = [move_name]
            if move_type:
                title_parts.append(move_type)
            result.append(' - '.join(title_parts))
        
        
        # 提取图片 (包括招式图和判定框图)
        images_container = element.find('div', class_='movedata-flex-images')
        if images_container:
            # 遍历所有图片容器 (包括 move-image 和 hitbox-image)
            # 我们需要处理所有直接子 div，因为它们包含了单独的图片项
            for img_wrapper in images_container.find_all('div', recursive=False):
                # 每个 wrapper 可能包含一个 movedatacargoimage div，或者直接包含内容
                cargo_img = img_wrapper.find('div', class_='movedatacargoimage')
                target_div = cargo_img if cargo_img else img_wrapper
                
                # 提取图片
                img = target_div.find('img')
                if img:
                    md_img = self._convert_image(img)
                    if md_img:
                        result.append(md_img)
                        
                    # 提取可能的文本描述（如 "Active Frame 1"）
                    # 文本通常在 img 之后，可能是直接文本节点或 br 后的文本
                    text_content = target_div.get_text().strip()
                    if text_content:
                        result.append(text_content)
        
        # 提取 frame data 表格
        framedata_container = element.find('div', class_='movedata-flex-information')
        if framedata_container:
            # 所有 framedata divs
            all_framedata_divs = framedata_container.find_all('div', class_='movedata-flex-framedata')
            
            for fd_div in all_framedata_divs:
                # 获取招式输入指令
                name_div = fd_div.find('div', class_='movedata-flex-framedata-name')
                if name_div:
                    items = name_div.find_all('div', class_='movedata-flex-framedata-name-item')
                    name_texts = []
                    for item in items:
                        text = item.get_text().strip()
                        if text:
                            name_texts.append(text)
                    if name_texts:
                        result.append('\n'.join(name_texts))
                
                # Frame data 表格
                table_div = fd_div.find('div', class_='movedata-flex-framedata-table')
                if table_div:
                    table = table_div.find('table')
                    if table:
                        table_md = self._convert_table(table)
                        if table_md.strip():
                            result.append(table_md)
            
            # 属性列表
            for ul in framedata_container.find_all(['ul', 'ol'], recursive=False):
                list_md = self._convert_list(ul)
                if list_md.strip():
                    result.append(list_md)
            
            # 描述段落
            for p in framedata_container.find_all('p', recursive=False):
                if 'mw-empty-elt' not in p.get('class', []):
                    text = self._process_inline(p)
                    text = self._normalize_whitespace(text)
                    if text.strip():
                        result.append(f"\n{text}\n")
        
        return '\n'.join(result)
    
    def _convert_theorybox(self, element) -> str:
        """转换 TheoryBox 理论框"""
        result = []
        
        # 标题
        title_div = element.find('div', class_='TheoryBoxTitle')
        if title_div:
            title_text = self._clean_text(title_div.get_text())
            if title_text:
                result.append(f"\n**{title_text}**\n")
        
        # 难度
        difficulty_div = element.find('div', class_='TheoryBoxDifficulty')
        if difficulty_div:
            diff_text = self._clean_text(difficulty_div.get_text())
            if diff_text:
                result.append(f"*{diff_text}*\n")
        
        # 内容
        content_div = element.find('div', class_=lambda x: x and 'TheoryBoxContent' in x)
        if content_div:
            content_md = self._convert_container(content_div)
            if content_md.strip():
                result.append(content_md)
        
        # 视频区域（如果有）
        video_div = element.find('div', class_='TheoryBoxVidArea')
        if video_div:
            video_md = self._convert_container(video_div)
            if video_md.strip():
                result.append(video_md)
        
        return '\n'.join(result)
    
    def _convert_collapsible(self, element) -> str:
        """转换 collapsible 折叠内容"""
        result = []
        
        # 尝试获取折叠标题
        toggle = element.find(class_='mw-collapsible-toggle')
        if toggle:
            toggle_text = self._clean_text(toggle.get_text())
            if toggle_text and toggle_text.lower() not in ['expand', 'collapse', '[expand]', '[collapse]']:
                result.append(f"\n**{toggle_text}**\n")
        
        # 获取内容
        content = element.find(class_='mw-collapsible-content')
        if content:
            content_md = self._convert_container(content)
            if content_md.strip():
                result.append(content_md)
        else:
            # 如果没有专门的内容容器，转换整个元素
            content_md = self._convert_container(element)
            if content_md.strip():
                result.append(content_md)
        
        return '\n'.join(result)
    
    def _convert_container(self, element) -> str:
        """转换容器元素"""
        parts = []
        for child in element.children:
            if hasattr(child, 'name') and child.name:
                md = self._convert_element(child)
                if md and md.strip():
                    # 检查是否是导航按钮（特殊处理 sc-btn 类）
                    is_nav_btn = False
                    if child.name == 'div' and 'sc-btn' in child.get('class', []):
                         is_nav_btn = True
                    elif child.name == 'a':
                         # 检查 a 标签内部是否有 sc-btn div
                         div = child.find('div', class_='sc-btn')
                         if div:
                             is_nav_btn = True
                    elif child.name == 'span' and 'plainlinks' in child.get('class', []):
                         # 检查 span 内部是否有 sc-btn
                         if child.find('div', class_='sc-btn'):
                             is_nav_btn = True

                    if is_nav_btn:
                         parts.append(md + " ") # 添加空格分隔
                    else:
                         parts.append(md)
            elif isinstance(child, NavigableString):
                text = str(child).strip()
                if text:
                    parts.append(text + " ") # 文本节点添加空格防止连粘
        
        return ''.join(parts)

    def _convert_figure(self, element) -> str:
        """转换 figure 元素（图片+标题）"""
        parts = []
        
        # 提取图片/链接
        # figure 通常包含一个 a > img 结构，或者直接 img
        # 我们优先提取这些作为主体
        
        # 查找图片部分
        img_part = ""
        # 尝试找 a > img
        a_tag = element.find('a', class_='mw-file-description')
        if not a_tag:
            a_tag = element.find('a', class_='image')
            
        if a_tag:
            img_part = self._convert_link(a_tag)
        else:
            # 直接找 img
            img = element.find('img')
            if img:
                img_part = self._convert_image(img)
        
        if img_part:
            parts.append(img_part)
        
        # 提取标题 (figcaption)
        figcaption = element.find('figcaption')
        if figcaption:
            caption_text = self._convert_container(figcaption)
            if caption_text.strip():
                # 标题另起一行
                parts.append(caption_text.strip())
        
        # 如果没有找到特定的结构，退回到普通容器处理
        if not parts:
            return self._convert_container(element)
            
        # 组合：图片 + 换行 + 标题
        return "\n" + "\n\n".join(parts) + "\n"
    

    def _convert_span(self, element) -> str:
        """转换 span 元素"""
        text = self._convert_container(element)
        if not text.strip():
            return ""
            
        classes = element.get('class', [])
        
        # 检查是否有颜色类
        color = None
        is_class_color = False
        for cls_name, color_code in self.TEXT_COLORS.items():
            if cls_name in classes:
                color = color_code
                is_class_color = True
                break
        
        # 如果没有类颜色，检查内联样式
        if not color:
            style = element.get('style', '')
            if style:
                # 简单的正则匹配 color: ...
                match = re.search(r'color:\s*([^;]+)', style, re.IGNORECASE)
                if match:
                    color = match.group(1).strip()
        
        if color:
            # 使用 HTML span 加上内联样式来实现颜色
            if is_class_color:
                # 类定义的颜色通常也是强调，加粗
                # 处理空格，移到加粗外
                suffix = " " if text.endswith(" ") else ""
                return f'**<span style="color:{color}">{text.strip()}</span>**{suffix}'
            else:
                # 内联颜色，保持原样（如果内部有 b 标签，文本已经是加粗的）
                # 注意：如果内部 b 标签已经处理了空格，这里 text 可能类似于 "**+6** "
                # 直接包裹 span 即可，style span 通常不影响内部 markdown 解析（只要解析器支持）
                # 但为了安全，如果 span 内容首尾有空格，最好也在 span 外面？
                # 不，<span> Text </span> 是合法的。
                return f'<span style="color:{color}">{text}</span>'
            
        return text

    def _convert_image(self, element) -> str:
        """转换图片"""
        alt = element.get('alt', '')
        src = element.get('src', '')
        
        # 跳过无意义的图片
        if not src:
            return ""
            
        # 处理相对路径
        if src.startswith('//'):
            src = f"https:{src}"
        elif src.startswith('/'):
            src = f"https://wiki.supercombo.gg{src}"
        
        # 跳过纯装饰性图标 (icon)，但保留可能有意义的图片（如按键图标）
        # 很多按键图标(Qcf.png, etc)被标记为 decorative 或没有 alt，但在此上下文中很重要
        # 如果是 table 中的图片，通常保留
        
        # 如果看起来像系统 UI 图标，跳过
        if 'citizen' in src.lower() or 'search' in src.lower():
            if alt:
                return alt
            return ""

        return f"![{alt}]({src})"
    
    def _convert_link(self, element) -> str:
        """转换链接"""
        href = element.get('href', '')
        # 使用 _process_inline 获取链接内的混合内容（文本+图片）
        # 但为了避免无限递归，我们需要手动处理 children
        content_parts = []
        for child in element.children:
            if isinstance(child, NavigableString):
                text = str(child).strip()
                if text:
                     content_parts.append(self._clean_text(text))
            elif child.name == 'img':
                 content_parts.append(self._convert_image(child))
            elif child.name == 'div' and 'sc-btn' in child.get('class', []):
                 # 特殊处理按钮
                 content_parts.append(child.get_text().strip())
            elif hasattr(child, 'children'):
                 # 递归处理 span, b, i 等
                 # 由于 _process_inline 会再次调用 _convert_link (如果遇到 a)，但这里已经是 a 的 children，
                 # 理论上 a 不会嵌套 a。我们暂时复用 _process_inline 处理非 a 子元素
                 if child.name != 'a':
                    part = self._process_inline(child)
                    if part:
                        content_parts.append(part)
        
        text = " ".join(content_parts).strip()
        
        if not text:
            return ""
        
        # 跳过编辑链接
        if 'action=edit' in href:
            return ""
        
        # 跳过空链接
        if not href or href == '#':
            return text
        
        return f"[{text}]({href})"
    
    def _process_inline(self, element) -> str:
        """处理内联内容"""
        parts = []
        
        if not hasattr(element, 'children'):
            return self._clean_text(str(element)) if str(element).strip() else ""
        
        for child in element.children:
            if isinstance(child, NavigableString):
                text = str(child)
                if text.strip():
                    parts.append(text)
            elif child.name in self.SKIP_TAGS:
                continue
            elif self._should_skip_element(child):
                continue
            elif child.name == 'br':
                parts.append("\n")
            elif child.name in ['strong', 'b']:
                text = self._clean_text(child.get_text())
                if text:
                    parts.append(f"**{text}**")
            elif child.name in ['em', 'i']:
                text = self._clean_text(child.get_text())
                if text:
                    parts.append(f"*{text}*")
            elif child.name == 'code':
                text = child.get_text()
                if text:
                    parts.append(f"`{text}`")
            elif child.name == 'a':
                md = self._convert_link(child)
                if md:
                    parts.append(md)
            elif child.name == 'span':
                # 使用专门的 span 转换方法
                # text = self._process_inline(child) # 原始逻辑
                # if text.strip():
                #     parts.append(text)
                
                # 新逻辑:
                span_md = self._convert_span(child)
                if span_md:
                    parts.append(span_md)
            elif child.name == 'img':
                md = self._convert_image(child)
                if md:
                    parts.append(md)
            elif child.name in ['ul', 'ol']:
                list_md = self._convert_list(child)
                if list_md:
                    parts.append(list_md)
            elif child.name == 'table':
                table_md = self._convert_table(child)
                if table_md:
                    parts.append(table_md)
            elif child.name == 'div':
                div_md = self._convert_div(child)
                if div_md:
                    parts.append(div_md)
            else:
                text = self._process_inline(child)
                if text.strip():
                    parts.append(text)
        
        return ''.join(parts)
    
    def _normalize_whitespace(self, text: str) -> str:
        """规范化空白字符，去除多余缩进"""
        lines = text.split('\n')
        normalized = []
        for line in lines:
            stripped = line.strip()
            # 保留列表缩进 (必须后跟空格，避免匹配到 *斜体*)
            if stripped.startswith('- ') or stripped.startswith('* ') or stripped.startswith('+ '):
                # 计算原始缩进
                original_indent = len(line) - len(line.lstrip())
                if original_indent > 0:
                    # 保留相对缩进
                    normalized.append('  ' * (original_indent // 2) + stripped)
                else:
                    normalized.append(stripped)
            else:
                normalized.append(stripped)
        return '\n'.join(normalized)
    
    def _clean_text(self, text: str) -> str:
        """清理文本"""
        # 规范化空白
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _clean_markdown(self, text: str) -> str:
        """清理生成的 Markdown"""
        # 移除 MediaWiki 缓存信息
        patterns_to_remove = [
            r'NewPP limit report.*?(?=\n#|\n\n|\Z)',
            r'Cached time:.*',
            r'Cache expiry:.*',
            r'Reduced expiry:.*',
            r'Complications:.*',
            r'CPU time usage:.*',
            r'Real time usage:.*',
            r'Preprocessor visited node count:.*',
            r'Revision size:.*',
            r'Post‐expand include size:.*',
            r'Template argument size:.*',
            r'Highest expansion depth:.*',
            r'Expensive parser function count:.*',
            r'Unstrip recursion depth:.*',
            r'Unstrip post‐expand size:.*',
            r'Transclusion expansion time report.*',
            r'\d+\.\d+%\s+\d+\.\d+\s+\d+\s+.*Template:.*',
            r'Saved in parser cache with key.*',
            r'Rendering was triggered because:.*',
        ]
        
        for pattern in patterns_to_remove:
            text = re.sub(pattern, '', text, flags=re.DOTALL | re.MULTILINE)
        
        # 移除导航部分
        text = re.sub(r'\n## SF6 Navigation\s*\n.*', '', text, flags=re.DOTALL)
        
        # 移除多余空行（保留最多两个换行）
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # 移除行尾空格
        lines = [line.rstrip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # 确保末尾有换行
        text = text.strip() + '\n'
        
        return text


def convert_file(html_path: str, output_dir: Optional[str] = None) -> Tuple[str, str]:
    """转换单个 HTML 文件"""
    input_path = Path(html_path)
    
    if output_dir:
        output_path = Path(output_dir) / (input_path.stem + '.md')
    else:
        output_path = input_path.parent / 'markdown' / (input_path.stem + '.md')
    
    # 确保输出目录存在
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 转换
    converter = UniversalHTMLConverter(str(input_path))
    markdown = converter.convert()
    
    # 写入文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown)
    
    return str(output_path), markdown


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='Universal HTML to Markdown Converter for SF6 Wiki Pages'
    )
    parser.add_argument(
        'files',
        nargs='*',
        help='HTML files to convert (default: all .html files in current directory)'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output directory (default: ./markdown)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    
    args = parser.parse_args()
    
    # 确定要处理的文件
    if args.files:
        html_files = [Path(f) for f in args.files]
    else:
        script_dir = Path(__file__).parent
        html_files = list(script_dir.glob('*.html'))
    
    if not html_files:
        print("No HTML files found to process.")
        return
    
    print(f"Found {len(html_files)} HTML file(s) to process")
    
    for html_file in html_files:
        print(f"Processing: {html_file.name}")
        
        try:
            output_path, markdown = convert_file(str(html_file), args.output)
            print(f"  -> Saved to: {output_path}")
            if args.verbose:
                print(f"     Size: {len(markdown)} bytes")
        except Exception as e:
            print(f"  -> Error: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()
    
    print("\nDone!")


if __name__ == '__main__':
    main()
