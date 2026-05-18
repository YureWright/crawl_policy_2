import requests # type: ignore
import json
import re
import config
import random
import log

def download_attachment(data_url):
    def download_file(item, folder_path):
        c=1
        d=0
        # 定义需要替换的不合规字符集合（可根据实际需求补充）
        invalid_chars = r'[<>:"/\\|?*]'
        # 用 '-' 替换所有匹配到的不合规字符
        valid_name = re.sub(invalid_chars, '-', item['title'])
        for url in item['url_1']:
            while True:

                ##网址净化
                print(url)
                url = url.replace('10.128.1.126:50801/', 'www.gov.cn/')
                print(url)
                if not url.lower().startswith(('http://', 'https://')):
                # 拼接前缀
                    url = f'http://www.gov.cn{url}' if url.startswith('/') else f'http://www.gov.cn/{url}'
                    log.run_logger.info(f"成功替换，url:{url}")
                    
                try:    
                    # 随机选择User-Agent
                    headers = {'User-Agent': random.choice(config.USER_AGENTS)}
                    
                    # 发送请求并下载内容
                    response = requests.get(url, headers=headers, timeout=10)
                    with open(f"{folder_path}/{valid_name}_附件_{c}.{url.split('.')[-1]}", 'wb') as f:
                        f.write(response.content)
                    c+=1
                    break
                except Exception as e:
                    log.run_logger.info(f"{item['title']}重试中,错误：{e}")
                    d+=1
                    if d>=4:
                        log.download_warning_logger.error(f"{item['title']}附件未成功提取，错误：{e}/n",exc_info=True)
                        break
        return c-1
    a=0
    b=0
    for item in data_url:
        item["url_1"] = item["attachment_link"]
        if item["url_1"]:
            a+=1
            b_0=download_file(item, config.ATTACKMENT_DOWNLOAD_FILENAME)
            b+=b_0
            log.run_logger.info(f"已爬取{a}篇政策附件，共{b}个附件")

    log.run_logger.info(f"爬取完成，爬取{a}篇政策附件，共{b}个附件，已保存到{config.ATTACKMENT_DOWNLOAD_FILENAME}")

if __name__ == "__main__":
    with open(config.ATTACKMENT_DOWNLOAD_INPUT_FILENAME_1, 'r', encoding='utf-8') as f1:
        data_url_1 = json.load(f1)
    with open(config.ATTACKMENT_DOWNLOAD_INPUT_FILENAME_2, 'r', encoding='utf-8') as f2:
        data_url_2 = json.load(f2)
    data_url=data_url_2+data_url_1
    download_attachment(data_url)


# title=[
#     "关于印发《开展农民专业合作社合作社“空壳社”专项清理工作方案》的通知",
#     "农业农村部 生态环境部 自然资源部 国家发展和改革委员会 财政部 科学技术部 工业和信息化部 商务部 国家市场监督管理总局 中国银行保险监督管理委员会关于加快推进水产养殖业绿色发展的若干意见",
#     "农业农村部 国家发展改革委 财政部 中国人民银行 国家税务总局 国家市场监督管理总局关于开展土地经营权入股发展农业产业化经营试点的指导意见",
#     "农业农村部 发展改革委 科技部 工业和信息化部 财政部 商务部 卫生健康委 市场监管总局 银保监会关于进一步促进奶业振兴的若干意见",
#     "农业农村部办公厅 财政部办公厅关于开展国家现代农业产业园创建绩效评价和认定工作的通知",
#     "农业农村部办公厅关于2018年农业行政处罚案卷评查情况的通报",
#     "农业农村部办公厅关于开展2018年度“菜篮子”市长负责制考核工作的通知",
#     "农业农村部关于2018年第二期兽药质量监督抽检情况的通报",
#     "农业农村部办公厅关于开展2018年度远洋渔业企业资格和远洋渔业项目年度审查工作的通知",
#     "中华人民共和国农业农村部公告第111号",
#     "中华人民共和国农业农村部公告第75号",
#     "农业农村部办公厅关于做好2018年花卉产业数据统计工作的通知",
#     "农业农村部办公厅关于开展2018年国家现代农业示范区建设水平监测评价工作的通知"
# ]

# with open('plciwtn政策文件库_complete\\conanda\\result_all\\succeed_final.json', 'r', encoding='utf-8') as f:
#     data_url = json.load(f)
# for item in data_url:
#     item["url_1"] = item["attachment_links"]
#     if item['title'] in title:
#         if item["url_1"]:
#             a+=1
#             b_0=download_file(item, "D:\实习\附件下载\国务院部门")
#             b+=b_0
#             print(f"已爬取{a}篇政策附件，共{b}个附件")

# print(f"爬取完成，爬取{a}篇政策附件，共{b}个附件，现存警告：{warnings}")