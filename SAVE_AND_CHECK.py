import json
import os
import logging
from datetime import datetime
import log


def save_results(results, filename):
    """保存爬取结果到JSON文件"""
    try:
        # 确保保存目录存在
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        log.save_logger.info(f"已保存 {len(results)} 条数据到 {filename}")
    except Exception as e:
        log.save_logger.warning(f"保存文件失败: {e}",exc_info=True)

        

def has_bordered_table_in_content(page):
    """检查内容区域是否包含带边框的表格"""
    content_div = page.query_selector('#UCAP-CONTENT')
    if not content_div:
        return False
    
    # 查找内容区域内的表格
    tables = content_div.query_selector_all('table')
    for table in tables:
        # 检查表格自身边框属性
        border_attr = table.get_attribute('border')
        if border_attr and int(border_attr) > 0:
            return True
        
        # 检查表格样式里的边框设置
        style = table.get_attribute('style')
        if style and ('border' in style or 'solid' in style):
            return True
        
        # 检查单元格边框
        cells = table.query_selector_all('td, th')
        for cell in cells:
            cell_style = cell.get_attribute('style')
            if cell_style and ('border' in cell_style or 'solid' in cell_style):
                return True
    
    return False





