# PikPak2Thunder

Windows 桌面工具，用于浏览 PikPak 公开分享，并通过本机 OpenList 尝试将文件秒传到自己的迅雷云盘。仅处理你有权访问和保存的文件。非官方项目，与 PikPak、迅雷没有隶属关系。

[从源码启动](#从源码启动) · [手机连接](#手机连接) · [保存与重试](#保存与重试)

## 界面预览

<table>
<tr><th width="74%">Windows · 全局搜索与勾选</th><th>手机浏览器 · 分享目录</th></tr>
<tr><td valign="top"><img src="docs/desktop.png" alt="桌面端搜索旅行并勾选文件夹" width="100%"></td><td><img src="docs/mobile.png" alt="手机端选择目录与批量秒传" width="100%"></td></tr>
</table>

截图使用模拟数据。手机页面由 Windows 客户端提供，两端共用本机迅雷授权、当前任务和最近一批结果。手机关闭页面后，电脑仍可继续执行任务。

## 保存与重试

1. 粘贴 PikPak 公开分享链接并解析。输入关键词即可搜索未展开的子目录。勾选文件夹会包含其全部后代，包括名称未匹配的文件。
2. 选择「批量秒传」。所有目标均位于迅雷的 `/稍后看` 下。单独勾选的文件默认进入 `/稍后看/单个文件`，可手动填写路径。整夹按下表保存，缺少的目录会自动创建。

| 勾选内容 | 整夹保存栏 | 目标目录 |
| --- | --- | --- |
| 文件夹 A | 留空 | `/稍后看/A` |
| 文件夹 A | 旅行/春季 | `/稍后看/旅行/春季` |
| 文件夹 A 和 B | 旅行 | `/稍后看/旅行/A` 和 `/稍后看/旅行/B` |

3. 如果一个目录创建失败，程序会继续处理其他目录。若迅雷提示目录名含敏感词，等本批结束后，在「转存结果」点击「改名并重试」，为受影响的目录输入新名称。只调整本次待处理的目标，不改动原分享。
4. 「重试失败及未处理」跳过已校验和已存在的文件。目标大小和 GCID 均一致才视为匹配，同名冲突不会覆盖。重试队列仅保留本次运行的最近一批，开始新批次、清空记录或退出前请先处理待重试项。CSV 可用于核对，不能用于恢复队列。

<details><summary>查看目录改名与重试示例</summary>

![目录被拒绝后，其他文件仍能完成校验](docs/retry.png)

</details>

程序使用仅提供元数据的临时本机挂载。秒传依赖目标服务已有相同内容且允许关联。未命中时本机服务拒绝文件内容请求，不会下载原文件。异常退出后可在 OpenList 检查残留的临时挂载。支持 Windows 手动系统代理，不解析 PAC。不支持需要提取码或交互验证的分享。

## 从源码启动

环境为 Windows x64、Python 3.11。先从 [OpenList 官方发行页](https://github.com/OpenListTeam/OpenList/releases/tag/v4.2.10) 下载 v4.2.10 的 openlist-windows-amd64.zip，将 openlist.exe 放到项目根目录的 OL 文件夹。程序校验该版本的二进制 SHA-256。仓库不附带二进制和任何个人配置。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

首次启动设置本机管理员密码。打开 OpenList，在存储管理中添加普通迅雷驱动，挂载路径为 `/迅雷`。服务仅监听 127.0.0.1:15244。第三方登录可能需要短信验证，接口变更也可能影响可用性。

## 手机连接

手机访问可选。需要一台开机、联网且保持唤醒的 Windows 电脑。无需自购域名或云服务器。

1. **准备电脑**。按照上节完成迅雷挂载，确认桌面端显示「已连接」。电脑和手机安装 [Tailscale](https://tailscale.com/download)，用同一账号登录并连接同一私有网络。确认手机的设备列表里能看到这台电脑。
2. **启用私网 HTTPS**。按照 [Tailscale HTTPS 指南](https://tailscale.com/kb/1153/enabling-https) 启用 MagicDNS 和 HTTPS 证书，并允许 [Tailscale Serve](https://tailscale.com/docs/reference/tailscale-cli/serve)。签发证书前请注意设备域名会进入公开证书透明度日志。仅需 Serve，请勿启用公网 Funnel。
3. **扫码配对**。桌面端点击「手机访问」。用手机系统相机扫描二维码，在自己的 Safari 或 Chrome 中打开。网页显示脱敏的迅雷账号状态后即可解析分享。手机无需输入迅雷密码。
4. **验证外网访问**。保持两端 Tailscale 在线，手机关闭 Wi-Fi，改用移动数据刷新页面。电脑可最小化，支持托盘时也可按 `Ctrl+M` 隐藏。退出电脑程序会关闭服务，重开后需要重新扫码。

**请像保管密码一样保管二维码和完整链接。** 配对信息保存在浏览器本地。手机点「断开」仅清除当前浏览器的配对信息。若二维码泄露，立即在桌面端「手机访问」中点击「撤销全部配对并更换二维码」。

### 无法连接时

- **没有二维码**。确认 Tailscale 安装在 Windows 默认目录。打开 PowerShell 运行 `tailscale status` 和 `tailscale serve status --json`。程序会自动将私网 HTTPS 端口 `9443` 转发至随机本机端口。若已有其他服务占用 9443，请先核对现有配置。
- **首次提示 Serve 未启用**。可在 PowerShell 运行 `tailscale serve --https=9443 http://127.0.0.1:1`，按官方提示打开授权页。此命令仅用于触发授权，完成后按 Ctrl+C 停止该临时命令，让程序自动重试。不要把 OpenList 管理端口暴露给手机。
- **手机打不开页面**。确认两端 VPN 均已连接、网络访问规则允许手机访问电脑的 TCP 9443 端口。首次签发证书可能需要等待。若页面提示未配对，请重新扫码，单独复制域名不包含配对信息。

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
python retry_test.py
python desktop_retry_test.py
# 手机模拟测试需要安装 Microsoft Edge
python -m pip install playwright
python web_test.py
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --add-data "phone.html;." --name PikPak2Thunder main.py
```

## 许可

[AGPL-3.0](LICENSE.txt)。本项目参考 [OpenList](https://github.com/OpenListTeam/OpenList) 的 PikPak 客户端参数和迅雷驱动。界面使用 PyQt6。
