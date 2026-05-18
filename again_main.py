from playwright.sync_api import Playwright, sync_playwright, TimeoutError  # Playwright浏览器自动化库
from ChinaGov_get_url import run_category_extraction,run_document_extraction
from ChinaGov_multi_2_get_text import run_multithreaded
from download_attackment import download_attachment
from classify import sort_files_by_extension
import config
import log
import json

# 程序入口
if __name__ == "__main__":
    run_multithreaded(config.URL_LIST_PATH_FAILED,config.SUCCESS_FINAL_FAILED,config.TABLE_FAILED_BASE_FAILED)
    with open(config.SUCCESS_FINAL_FAILED, 'r', encoding='utf-8') as f1:
        data_url_1 = json.load(f1)
    with open(config.TABLE_FAILED_BASE_FAILED, 'r', encoding='utf-8') as f2:
        data_url_2 = json.load(f2)
    data_url=data_url_2+data_url_1
    download_attachment(data_url)
    folder_path = config.ATTACKMENT_DOWNLOAD_FILENAME
    sort_files_by_extension(folder_path)
    log.save_logger.info("文件分类完成！")