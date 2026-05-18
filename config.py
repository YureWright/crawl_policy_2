# 配置文件：存储所有可配置参数
from datetime import datetime

# 随机User-Agent池
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.71 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.71 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.71 Safari/537.36"
]

# 网页等待时间配置(毫秒)
BASE_WAIT_TIME = 1000  # 基础等待时间
RANDOM_WAIT_RANGE = (0, 1000)  # 随机等待时间范围
SHORT_WAIT_BASE = 500  # 短等待基础时间
SHORT_WAIT_RANGE = (0, 200)  # 短等待随机范围

# 文件保存路径配置
BASE_PATH="中国政府网政策文件库"
URLS_SAVE_PATH = f"{BASE_PATH}/政府文件全部数据.json"  # URL保存路径
SUCCESS_RESULTS_BASE = f"{BASE_PATH}/conanda/result_final/"  # 成功结果基础路径
SUCCESS_FINAL = f"{SUCCESS_RESULTS_BASE}/succeed_final.json"  # 最终成功结果
TEMP_BATCH_PATH = f"{BASE_PATH}/conanda/result_temp/"  # 临时批次结果路径
TABLE_FAILED_BASE = f"{SUCCESS_RESULTS_BASE}/table_failed.json"  # 含表格的失败结果基础路径
ERROR_RESULTS_BASE = f"{BASE_PATH}/conanda/result_failed/crawl_error_"  # 爬取错误结果基础路径
URL_LIST_PATH = f"{BASE_PATH}/政府文件全部数据.json"   # URL列表路径
URL_LIST_PATH_FAILED=""##爬取失败列表时请修改
SUCCESS_FINAL_FAILED=f"{BASE_PATH}/conanda/result_again/again_final.json"##爬取失败列表时请修改
TABLE_FAILED_BASE_FAILED=f"{BASE_PATH}/conanda/result_again/again_table.json"##爬取失败列表时请修改
ATTACKMENT_DOWNLOAD_FILENAME=f"{BASE_PATH}/attachment" 
WARNINGS_AND_LOG_PATH=f"{BASE_PATH}/warnings_and_log"
WARNINGS_PATH=f"{WARNINGS_AND_LOG_PATH}/warnings"
LOG_PATH=f"{WARNINGS_AND_LOG_PATH}/log"


#文件输入
ATTACKMENT_DOWNLOAD_INPUT_FILENAME_1=f"{SUCCESS_RESULTS_BASE}/succeed_final.json"
ATTACKMENT_DOWNLOAD_INPUT_FILENAME_2=f"{SUCCESS_RESULTS_BASE}/table_failed.json" 


date_str = datetime.now().strftime('%Y%m%d%H')
#日志与警告
URL_WARNING_FILENAME=f"{WARNINGS_PATH}/{date_str}_get_url_warnings.json"
CONTENT_WARNING_FILENAME=f"{WARNINGS_PATH}/{date_str}_get_content_warnings.json"
DOWNLOAD_WARNING_FILENAME=f"{WARNINGS_PATH}/{date_str}_attackment_load_warnings.json"

RUN_LOG_FILENAME=f"{LOG_PATH}/{date_str}_running_log.json"
SAVE_LOG_FILENAME=f"{LOG_PATH}/{date_str}_save_log.json"
ERROR_RECORD=f"{WARNINGS_PATH}/content_blank/{date_str}_error_record.txt"


# 爬虫配置
MAX_THREADS = 3  # 最大线程数
BATCH_SAVE_INTERVAL = 100  # 每多少条成功数据保存一次

# 网站配置
TARGET_URL = "https://www.gov.cn/zhengce/xxgk/"  # 目标网站URL

# 选择器配置
CATEGORY_SELECTOR = 'ul.subject_zt_children3 li a.bmfl_filter'  # 分类选择器
LIST_CONTAINER_SELECTOR = '.xxgkzn.conr_part.current_conr_part'  # 列表容器选择器
ITEM_SELECTOR = '.mobi-wrap.pchide ul li'  # 列表项选择器
NEXT_PAGE_SELECTOR = 'div[data-num][class*="whj_border"]:has-text("下一页")'  # 下一页选择器
CONTENT_DIV_SELECTOR = '#UCAP-CONTENT'  # 内容容器选择器
BD1_TABLE_SELECTOR = 'table.bd1'  # bd1表格选择器
HEADER_TABLE_SELECTOR = '.policyLibraryOverview_header table'  # 头部表格选择器
MOBILE_LIST_SELECTOR = '.policyLibraryOverview_header .mobileTable'  # 移动端列表选择器
