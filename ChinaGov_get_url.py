# -*- coding: utf-8 -*-
"""
政府网站政策文件分类爬取脚本
功能：访问中国政府网政策文件栏目，提取页面中的政策文件分类列表及对应文件URL
工具：使用Playwright进行浏览器自动化操作，模拟人类浏览行为，确保页面元素正确加载
注意：本脚本仅用于学习和信息收集，使用时请遵守网站robots协议及相关法律法规
"""

# 导入必要的库
import random  # 随机数生成，用于模拟人类操作的随机性
import re
import json
from config import (
    USER_AGENTS, TARGET_URL, CATEGORY_SELECTOR,
    BASE_WAIT_TIME, RANDOM_WAIT_RANGE, URLS_SAVE_PATH,
    SHORT_WAIT_BASE, SHORT_WAIT_RANGE, LIST_CONTAINER_SELECTOR,
    ITEM_SELECTOR, NEXT_PAGE_SELECTOR
)
from playwright.sync_api import Playwright, sync_playwright, TimeoutError  # Playwright浏览器自动化库
from SAVE_AND_CHECK import save_results
import log



def run_category_extraction(playwright: Playwright) -> list:
    """
    核心函数：执行浏览器自动化操作，访问目标网站并提取政策文件分类
    参数：playwright - Playwright实例，用于控制浏览器
    返回：提取到的政策文件分类列表
    """
    # 1. 启动浏览器
    # 使用Chromium内核（Chrome浏览器开源版本），headless=False表示显示浏览器窗口（便于调试）
    browser = playwright.chromium.launch(headless=False)
    # 创建新的浏览器上下文，设置随机User-Agent模拟不同设备
    context = browser.new_context(
            user_agent=random.choice(USER_AGENTS)
        )
    # 在上下文内创建新页面（标签页）
    page = context.new_page()

    document_types = []
    try:
        # 2. 访问目标网站：中国政府网政策文件栏目
        page.goto(TARGET_URL)
        # 随机等待，模拟人类浏览时的停留，避免操作过快被识别为爬虫
        page.wait_for_timeout(BASE_WAIT_TIME + random.randint(*RANDOM_WAIT_RANGE))


        # 3. 提取政策文件分类列表
        # 等待分类元素加载完成（超时时间由Playwright默认控制，通常为30秒）
        # 选择器说明：ul.subject_zt_children3 表示特定的无序列表，li a.bmfl_filter表示列表项中的链接
        page.wait_for_selector(CATEGORY_SELECTOR)
        
        # 定位所有符合条件的链接元素，提取文本内容（分类名称）
        elements = page.query_selector_all(CATEGORY_SELECTOR)
        # 遍历元素列表，获取每个分类的文本并去除前后空格
        document_types = [element.text_content().strip() for element in elements]
        # 打印提取到的分类列表，验证结果
        log.run_logger.info(f"提取到的政策文件分类：{document_types}")
        
    except Exception as e:
        # 捕获并打印执行过程中的异常（如元素未找到、超时等）
        log.url_warning_logger.error(f"程序执行过程中发生错误：{e}", exc_info=True)
        
    finally:
        # 无论是否发生异常，均关闭浏览器，释放资源
        browser.close()
        log.run_logger.info("浏览器已关闭")
        print("document_types")
        return document_types


def run_document_extraction(playwright: Playwright, document_types) -> None:
    """
    核心执行函数：完成浏览器初始化、页面访问、分类筛选、多页数据提取及自动翻页
    参数：
        playwright - Playwright实例，用于创建浏览器
        class_choice - 要爬取的政策文件分类
    """
    all_results = []
    for class_choice in document_types:
        print(document_types)
        print(class_choice)
        # 1. 初始化浏览器环境
        browser = playwright.chromium.launch(headless=False)  # 显示浏览器窗口（调试用）
        context = browser.new_context(
            user_agent=random.choice(USER_AGENTS)  # 随机选择User-Agent
        )
        page = context.new_page()  # 创建新页面

        # 存储所有页面的爬取结果
        current_page = 1  # 记录当前页码

        try:
            # 2. 访问目标页面
            page.goto(TARGET_URL)
            page.wait_for_timeout(BASE_WAIT_TIME + random.randint(*RANDOM_WAIT_RANGE))  # 随机等待

            # 3. 筛选指定分类
            page.get_by_role("link", name=class_choice).click()
            page.wait_for_timeout(SHORT_WAIT_BASE + random.randint(*SHORT_WAIT_RANGE))  # 等待

            # 4. 自动翻页爬取逻辑
            while True:
                log.run_logger.info(f"\n===== 开始爬取第 {current_page} 页 =====")

                # 等待列表元素加载完成（最多等待10秒）
                try:
                    page.wait_for_selector(LIST_CONTAINER_SELECTOR, timeout=10000)
                except TimeoutError:
                    log.url_warning_logger.error(f"第 {current_page} 页列表加载超时，终止爬取", exc_info=True)
                    break

                # 提取当前页数据
                li_elements = page.query_selector_all(ITEM_SELECTOR)
                current_page_results = []

                for li in li_elements:
                    a_tag = li.query_selector('a')
                    if a_tag:
                        title = a_tag.text_content().strip()
                        url = a_tag.get_attribute('href')
                        clas=re.sub(r'[^\u4e00-\u9fff]', '', class_choice)
                        current_page_results.append({"title": title, "url": url,"class":clas})

                # 保存当前页结果
                all_results.extend(current_page_results)
                log.run_logger.info(f"第 {current_page} 页爬取完成，共 {len(current_page_results)} 条数据")

                # 5. 判断是否需要继续翻页
                try:
                        # 定位"下一页"按钮（通过文本和class筛选）
                    next_button = page.query_selector(NEXT_PAGE_SELECTOR)
                    if not next_button:
                        log.run_logger.info("未找到下一页按钮，终止爬取")
                        break

                    # 获取按钮的class属性
                    button_class = next_button.get_attribute("class")
                    print(button_class)
                    # 判断是否为最后一页：包含whj_hoverDisable则不可点击
                    if "whj_hoverDisable" in button_class:
                        log.run_logger.info("已到达最后一页（按钮不可点击），终止爬取")
                        break
                    # 非最后一页：包含whj_hover则可点击
                    elif "whj_hover" in button_class:
                        log.run_logger.info("点击下一页...")
                        next_button.click()
                        page.wait_for_load_state("networkidle")  # 等待新页面加载
                        current_page += 1
                        page.wait_for_timeout(BASE_WAIT_TIME + random.randint(*RANDOM_WAIT_RANGE))
                    else:
                        log.run_logger.warning("未知按钮状态，终止爬取")
                        break

                except Exception as e:
                    log.run_logger.warning(f"翻页失败：{e}，已到达最后一页")
                    break

            # 6. 输出总结果
            log.run_logger.info(f"\n====={class_choice} 爬取完成 =====")
            log.run_logger.info(f"共爬取 {current_page} 页，累计 {len(all_results)} 条数据")

        except Exception as e:
            log.url_warning_logger.error(f"\n程序执行异常：{e}",exc_info=True)

        finally:
            browser.close()  # 确保浏览器关闭
            log.run_logger.info("\n浏览器已关闭")
    save_results(all_results,URLS_SAVE_PATH)    
    log.run_logger.info(f"爬取完成，累计 {len(all_results)} 条数据")


# 程序入口
if __name__ == "__main__":
    with sync_playwright() as playwright:
        # 首先提取政策分类
        document_types = run_category_extraction(playwright)
        # 然后爬取每个分类下的文件
        run_document_extraction(playwright, document_types)
