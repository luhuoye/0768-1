# 小生器（xiaoshengqi）1.0.0

Windows 本地小说生成器。上传本目录所有文件（包括 .github/workflows/build.yml），在 GitHub Actions 手动运行 Build Windows。构建下载默认 Q5_K_M 模型和 CPU llama.cpp，使用 PyInstaller 打包 Python，再用 Inno Setup 制作安装程序。安装产物为分卷安装包：将 installer_output 中所有文件放在同一目录，运行 Setup.exe。需要充足磁盘、网络及 GitHub Actions 配额。未在 Windows 或 GitHub 实测；上游资产名称变化可能导致构建失败。

小说导出：TXT、Markdown、DOCX、HTML、PDF。测试模式禁止导出。历史保存在 Documents/xiaoshengqi/history.db。设备 ID 和离线授权沿用原版，独立激活码生成器不在本仓库。离线一次性状态可被删除或恢复，不能保证防篡改。测试模式无法保证阻止系统截图或外部读取。

图标由用户提供的图片裁切制作。版本资源包含文件说明、产品名、版本、版权和开发者；Windows 语言为简体中文。安装程序分卷不可缺失。模型和第三方组件各自遵循其许可证。
