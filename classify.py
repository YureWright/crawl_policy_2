import os
import shutil
import config
import log

def sort_files_by_extension(source_dir):
    """
    将源文件夹中的文件按后缀名分类到相应的子文件夹中
    
    参数:
        source_dir: 源文件夹路径
    """
    # 检查源文件夹是否存在
    if not os.path.isdir(source_dir):
        log.save_logger.error(f"错误：{source_dir} 不是一个有效的文件夹路径",exc_info=True)
        return
    
    # 遍历源文件夹中的所有项目
    for item in os.listdir(source_dir):
        item_path = os.path.join(source_dir, item)
        
        # 只处理文件，跳过文件夹
        if os.path.isfile(item_path):
            # 获取文件后缀名（不包含点）
            file_ext = os.path.splitext(item)[1][1:].lower()
            
            # 如果没有后缀名，使用"no_extension"作为文件夹名
            if not file_ext:
                file_ext = "no_extension"
            
            # 创建对应的子文件夹路径
            target_dir = os.path.join(source_dir, file_ext)
            
            # 如果子文件夹不存在，则创建
            if not os.path.exists(target_dir):
                os.makedirs(target_dir)
                log.save_logger.info(f"创建文件夹: {target_dir}")
            
            # 构建目标文件路径
            target_path = os.path.join(target_dir, item)
            
            # 如果目标文件已存在，在文件名后添加序号
            counter = 1
            while os.path.exists(target_path):
                name, ext = os.path.splitext(item)
                target_path = os.path.join(target_dir, f"{name}_{counter}{ext}")
                counter += 1
            
            # 移动文件
            shutil.move(item_path, target_path)
            log.save_logger.info(f"移动文件: {item} -> {file_ext}/{os.path.basename(target_path)}")

if __name__ == "__main__":
    # 这里可以替换为你的文件夹路径
    folder_path = config.ATTACKMENT_DOWNLOAD_FILENAME
    #folder_path = "D:\实习\附件下载\北京市政府"
    sort_files_by_extension(folder_path)
    log.save_logger.info("文件分类完成！")
