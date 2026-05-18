import random
import re
import json
import os
from datetime import datetime
import pandas as pd
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from config import (
    USER_AGENTS, CONTENT_DIV_SELECTOR, BD1_TABLE_SELECTOR,
    HEADER_TABLE_SELECTOR, MOBILE_LIST_SELECTOR, URL_LIST_PATH,
    SUCCESS_FINAL, TEMP_BATCH_PATH, TABLE_FAILED_BASE,
    ERROR_RESULTS_BASE, MAX_THREADS, BATCH_SAVE_INTERVAL,ERROR_RECORD
)
from playwright.sync_api import (
    Playwright,
    sync_playwright,
    TimeoutError
)
from SAVE_AND_CHECK import save_results,has_bordered_table_in_content
import log



def process_single_item(item, lock, all_results, failed_results, error_results, success_count, batch_count):
    """处理单个URL的爬取逻辑（包含success_count计数和batch_count批次参数）"""
    try:   
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(user_agent=random.choice(USER_AGENTS))
            page = context.new_page()

            # 提取表格数据
            try:
                # 网络请求无限重试逻辑
                while True:
                    try:
                        page.goto(item['url_1'])
                        page.wait_for_timeout(3)
                        break  # 成功则退出重试循环
                    except Exception as e:
                        log.content_warning_logger.error(f"URL {item['url_1']} 网络请求失败，重试中... 错误：{e}",exc_info=True)
                        import time
                        time.sleep(random.uniform(1, 3))  # 随机延迟1-3秒后重试

                data = {
                    "content": "",
                    "attachment_link": "",
                    "source_url": item['url_1']  # 记录来源URL，方便追溯
                }

                data["title"] = item['title']

                # 提取表格数据
                try:
                    # 1. 优先尝试提取 table.bd1 表格
                    bd1_table = page.query_selector(BD1_TABLE_SELECTOR)
                    if bd1_table:
                        log.run_logger.info(f"URL {item['url_1']} 找到 table.bd1，提取数据")
                        key_cells = bd1_table.query_selector_all('td:has(b)')
                        value_cells = [key_cell.query_selector('xpath=following-sibling::td') for key_cell in key_cells if key_cell.query_selector('xpath=following-sibling::td')]
                        for key_cell, value_cell in zip(key_cells, value_cells):
                            key = key_cell.inner_text().strip().replace('：', '')
                            value = value_cell.inner_text().strip()
                            data[key] = value

                    # 2. 若没有 table.bd1，尝试提取政策头部表格
                    else:
                        log.run_logger.info(f"URL {item['url_1']} 未找到 table.bd1，尝试提取政策头部表格")
                        header_table = page.query_selector(HEADER_TABLE_SELECTOR)
                        mobile_list = page.query_selector(MOBILE_LIST_SELECTOR)

                        # 优先处理表格结构（更常见）
                        if header_table:
                            log.run_logger.info(f"URL {item['url_1']} 找到政策头部表格")
                            rows = header_table.query_selector_all('tr')
                            
                            # 定义标准化的键名映射（处理不同页面可能的键名差异）
                            key_mapping = {
                                "标题": "标题",
                                "发文机关": "发文机关",
                                "发文字号": "发文字号",
                                "来源": "来源",
                                "主题分类": "主题分类",
                                "公文种类": "公文种类",
                                "成文日期": "成文日期"
                            }
                            
                            for row in rows:
                                cells = row.query_selector_all('td')
                                if len(cells) >= 2:  # 确保至少有两列
                                    # 处理四列的行（标题+发文机关）
                                    if len(cells) >= 4:
                                        # 第一组键值对
                                        key1_raw = cells[0].inner_text().strip().replace('：', '')
                                        key1 = key_mapping.get(key1_raw, key1_raw)  # 标准化键名
                                        value1 = cells[1].inner_text().strip()
                                        if key1 and value1:
                                            data[key1] = value1
                                        
                                        # 第二组键值对
                                        key2_raw = cells[2].inner_text().strip().replace('：', '')
                                        key2 = key_mapping.get(key2_raw, key2_raw)
                                        value2 = cells[3].inner_text().strip()
                                        if key2 and value2:
                                            data[key2] = value2
                                    
                                    # 处理两列的行（成文日期）
                                    elif len(cells) >= 2:
                                        key_raw = cells[0].inner_text().strip().replace('：', '')
                                        key = key_mapping.get(key_raw, key_raw)
                                        value = cells[1].inner_text().strip()
                                        if key and value:
                                            data[key] = value
                        

                        # 3. 都未找到时的提示
                        if not header_table:
                            log.run_logger.error(f"URL {item['url_1']} ,{item['title']}未找到任何表格或列表结构")
                except Exception as e:
                    log.run_logger.error(f"提取表格时出错：{e}",exc_info=True)

                # 提取正文和图片
                content_div = page.query_selector(CONTENT_DIV_SELECTOR)
                if content_div:
                    paragraphs = content_div.query_selector_all('p')
                    content = []
                    for para in paragraphs:
                        # 获取段落的完整HTML内容
                        para_html = page.evaluate('(element) => element.innerHTML', para)
                        if not para_html.strip():
                            continue
                        
                        # 检查段落中是否包含图片
                        img_in_para = para.query_selector('img')
                        if img_in_para:
                            img_url = img_in_para.get_attribute('src')
                            if img_url:
                                # 创建带图片标记的文本
                                img_marker = f"[图片地址：{img_url}]"
                                
                                # 获取图片的完整HTML
                                img_html = page.evaluate('(element) => element.outerHTML', img_in_para)
                                
                                # 在HTML中替换图片标签为标记
                                marked_html = para_html.replace(img_html, img_marker)
                                
                                # 创建临时元素提取文本（保留标记）
                                temp_div = page.evaluate_handle('document.createElement("div")')
                                
                                # 修正：将参数包装成对象传递
                                page.evaluate('({div, html}) => div.innerHTML = html', {'div': temp_div, 'html': marked_html})
                                
                                marked_text = temp_div.inner_text().strip()
                                content.append(marked_text)
                            else:
                                content.append(para.inner_text().strip())
                        else:
                            content.append(para.inner_text().strip())
                    
                    data["content"] = "\n".join(content)

                # 检查内容是否缺失
                if not data["content"]:
                    log.content_warning_logger.error(f"{item['title']}内容缺失,url:{item['url_1']}")
                    with open(ERROR_RECORD, "a", encoding="utf-8") as f:
                        f.write(f"{item['title']}内容缺失,url:{item['url_1']}")

                # 提取附件
                all_attachments = []
                content_div = page.query_selector(CONTENT_DIV_SELECTOR)
                if content_div:
                    all_imgs = content_div.query_selector_all('img')
                    img_urls = []
                    for img in all_imgs:
                        src = img.get_attribute('src')
                        if src:
                            full_img_url = urljoin(page.url, src)
                            img_urls.append(full_img_url)
                    all_attachments.extend(img_urls)

                # 提取附件（处理相对路径）
                    # 定位内容容器内的所有 <a> 标签
                    links = page.locator(f"{CONTENT_DIV_SELECTOR} a")
                    for i in range(links.count()):
                        href = links.nth(i).get_attribute('href')
                        if href:
                            abs_url = urljoin(item['url_1'], href)
                            all_attachments.append(abs_url)

                unique_attachments = list(dict.fromkeys(all_attachments))
                data["attachment_link"] = unique_attachments

                # 检查带边框表格（含表格：加入failed_results）
                if has_bordered_table_in_content(page):
                    with lock:
                        failed_results.append(data)
                    log.run_logger.info(f"URL {item['url_1']} 含边框表格，已加入表格失败列表")

                # 无表格：加入成功列表，计数+1，检查是否需中间保存
                else:
                    with lock:
                        all_results.append(data)
                        success_count[0] += 1  # 用列表包装计数，实现多线程修改
                        # 每BATCH_SAVE_INTERVAL条成功数据保存一次
                        if success_count[0] % BATCH_SAVE_INTERVAL == 0:
                            batch_count[0] += 1
                            temp_filename = f"{TEMP_BATCH_PATH}success_temp_batch_{batch_count[0]}.json"
                            save_results(all_results, temp_filename)
                            log.run_logger.info(f"已保存第 {batch_count[0]} 批（累计{BATCH_SAVE_INTERVAL}条）成功数据")
                    log.run_logger.info(f"URL {item['url_1']} 爬取成功（累计：{success_count[0]}条）")

            # 爬取异常：加入error_results（区分于表格失败）
            except Exception as e:
                date_str = datetime.now().strftime('%Y%m%d%H')
                error_data = {
                                "url": item['url_1'],
                                "error_msg": str(e),
                                "error_time":date_str,
                                "title":item['title'],
                                "class":item['class']
                            }
                with lock:
                    error_results.append(error_data)
                log.content_warning_logger.error(f"URL {item['url_1']} 爬取失败：{e}",exc_info=True)

            finally:
                browser.close()

    except Exception as e:
        date_str = datetime.now().strftime('%Y%m%d%H')
        error_data = {
            "url": item['url_1'],
            "error_msg": str(e),
            "error_time":date_str,
            "title":item['title'],
            "class":item['class']
        }
        with lock:
            error_results.append(error_data)
        log.content_warning_logger.error(f"URL {item['url_1']} 爬取失败：{e}",exc_info=True)


def run_multithreaded(url_path,save_path,table_path):
    # 共享变量：用列表包装（多线程可修改）
    all_results = []
    failed_results = []  # 仅含带表格的失败数据
    error_results = []   # 爬取过程异常的失败数据
    lock = threading.Lock()
    success_count = [0]  # 成功计数（列表形式，方便多线程修改）
    batch_count = [0]    # 批次计数

    # 加载URL列表
    with open(url_path, 'r', encoding='utf-8') as f:
        data_url = json.load(f)
    for item in data_url:
        item["url_1"] = item["url"]
        del item["url"]

    # 多线程并发
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = [
            executor.submit(
                process_single_item,
                item, lock, all_results, failed_results, error_results, success_count, batch_count
            ) for item in data_url
        ]
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                log.content_warning_logger.error(f"线程任务异常: {e}",exc_info=True)

    # 最终保存：区分不同结果
    # 1. 成功数据（含中间批次未覆盖的剩余数据）
    save_results(all_results, save_path)

    # 2. 带表格的失败数据
    save_results(failed_results, table_path)

    # 3. 爬取异常的失败数据
    final_error = f"{ERROR_RESULTS_BASE}{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_results(error_results, final_error)

    log.run_logger.info(f"\n爬取完成：成功 {len(all_results)} 条，含表格失败 {len(failed_results)} 条，爬取异常 {len(error_results)} 条")


if __name__ == "__main__":
    run_multithreaded(URL_LIST_PATH,SUCCESS_FINAL,TABLE_FAILED_BASE)
