# PikPak2Thunder

Windows 桌面工具，用于浏览 PikPak 公开分享，并通过本机 OpenList 尝试将文件秒传到自己的迅雷云盘。仅处理你有权访问和保存的文件。非官方项目，与 PikPak、迅雷没有隶属关系。

## 使用方式

1. 解析公开分享链接，逐层浏览或输入关键词搜索整个分享。多个关键词用空格分隔。搜索会读取分页目录，大分享可能需要较长时间。
2. 勾选文件或文件夹。修改关键词会重置搜索勾选，清空搜索可返回原目录。勾选整夹会包含全部子项，即使只有文件夹名称匹配。
3. 选择保存位置并点击「批量秒传」。单独选中的文件默认放在 `/云端转存/单个文件`，整夹保存在 `/云端转存/原文件夹名`。同名文件不覆盖。
4. 检查结果，可导出 CSV 或清空记录。成功校验要求目标大小和 GCID 均一致。未确认的项目可以稍后重查。

程序使用仅提供元数据的临时本机挂载。秒传依赖目标服务已有相同内容且允许关联。未命中时本机服务拒绝文件内容请求，不会下载原文件。异常退出后可在 OpenList 检查残留的临时挂载。支持 Windows 手动系统代理，不解析 PAC。不支持需要提取码或交互验证的分享。

## 从源码启动

环境为 Windows x64、Python 3.11。先从 [OpenList 官方发行页](https://github.com/OpenListTeam/OpenList/releases/tag/v4.2.10) 下载 v4.2.10 的 openlist-windows-amd64.zip，将 openlist.exe 放到项目根目录的 OL 文件夹。程序校验该版本的二进制 SHA-256。仓库不附带二进制和任何个人配置。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

首次启动设置本机管理员密码。打开 OpenList，在存储管理中添加普通迅雷驱动，挂载路径为 `/迅雷`。服务仅监听 127.0.0.1:15244。第三方登录可能需要短信验证，接口变更也可能影响可用性。

## 隐私与迁移

- 只在可信电脑上使用。程序通过 OpenList 管理权限读取挂载状态。配置位于 `%LOCALAPPDATA%\PikPak2Thunder\OpenList`，其中可能包含可用的登录凭据。请勿公开数据库、运行目录、日志或截图。
- 授权迁移使用 scrypt 派生密钥和 AES-256-GCM 加密。备份包含账号、密码及设备信息。请单独保管口令和备份，勿将其提交到仓库。加密仅保护备份文件，导入后由 OpenList 保存运行配置。
- 导入不会覆盖现有迅雷挂载。换设备后可能需要重新验证。

## 测试与打包

以下测试使用模拟目录和模拟转存，不需要个人账号。打包后将 OL 文件夹放在生成的 EXE 旁边。

```powershell
python search_test.py
python test_folders.py
python fail_test.py
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --name PikPak2Thunder main.py
```

## 许可

[AGPL-3.0](LICENSE.txt)。本项目参考 [OpenList](https://github.com/OpenListTeam/OpenList) 的 PikPak 客户端参数和迅雷驱动。界面使用 PyQt6。
