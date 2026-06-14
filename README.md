# 金融计算平台 Finance Platform

一个基于 Python + PySide6/Qt 的 Windows 本地桌面金融计算平台。界面采用左侧功能导航、中间参数输入、右侧结果/公式/风险提示、底部可隐藏图表/历史记录面板的结构。

## 功能模块 Modules

- 期权 Option：Black-Scholes / Black-Scholes-Merton、Call/Put、Greeks、IV、收益图、敏感性分析
- 金融计算器 Financial Calculator：PV、FV、Rate、N、PMT、复利、单利
- 贷款 Loan：等额本息、等额本金、月供、总利息、还款计划表
- 现金流 Cash Flow：NPV、IRR、MIRR、现金流表
- 债券 Bond：价格、YTM、久期、凸性
- 期权策略 Option Strategy：Covered Call、Protective Put、Bull/Bear Spread、Straddle、Strangle、Iron Condor
- 其他工具 Other Tools：折旧、手动汇率换算、收益率、CAGR、通胀调整

每次计算会自动写入 SQLite 历史记录，默认数据库位置：

```text
%LOCALAPPDATA%\FinancePlatform\finance_platform.db
```

## 项目结构 Project Structure

```text
finance_platform/
  core/          # 纯计算模块：options、financial、loan、cashflow、bond、strategies、misc
  ui/            # PySide6 界面：主窗口、通用控件、各功能面板
  storage/       # SQLite 存储
  charts/        # Matplotlib 图表和中文字体配置
  models/        # 数据模型
  resources/     # 图标、字体、样例文件等资源
tests/           # 基础计算测试
main.py          # 程序入口
requirements.txt
build_exe.ps1
build_installer.ps1
package_portable.ps1
FinancePlatform.spec
installer/FinancePlatform.iss
```

## 安装依赖 Install

建议使用虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

可选库：

```powershell
python -m pip install -r optional-requirements.txt
```

QuantLib 和 py_vollib 对 Python 版本和 wheel 支持比较敏感；第一版核心公式已自行实现，不依赖它们也可运行。

## 运行 Run

```powershell
python main.py
```

底部“图表 / 历史记录 Chart / History”区域可关闭，也可用 `Ctrl+J` 再次显示/隐藏。

## 测试 Test

```powershell
python -B -m unittest discover -s tests
```

`-B` 用于禁止写入 `.pyc`，在某些受限工作区里可以避免 `__pycache__` 写入问题。

## 打包 Windows EXE

方式一：使用脚本：

```powershell
.\build_exe.ps1
```

方式二：使用 spec：

```powershell
python -m PyInstaller --noconfirm --clean FinancePlatform.spec
```

生成文件：

```text
dist/FinancePlatform/FinancePlatform.exe
```

## 制作 Windows 安装包 Installer

安装包优先使用 Inno Setup 6。先安装 Inno Setup，并确保 `ISCC.exe` 在 PATH 中，或位于默认安装目录：

```text
C:\Program Files (x86)\Inno Setup 6\ISCC.exe
```

然后执行：

```powershell
.\build_installer.ps1
```

生成文件：

```text
release\FinancePlatform_Setup_v1.0_Windows_x64.exe
```

安装包默认安装到：

```text
C:\Program Files\FinancePlatform
```

安装时允许用户自定义安装路径，并会请求管理员权限。安装完成后会创建开始菜单快捷方式；桌面快捷方式默认勾选，用户可以在安装向导中取消。

程序本体、DLL、Qt 插件、resources、README 等文件会安装到安装目录。用户数据不会写入 `Program Files`，历史记录、日志和 SQLite 数据库保存到：

```text
%LOCALAPPDATA%\FinancePlatform
%LOCALAPPDATA%\FinancePlatform\logs
%LOCALAPPDATA%\FinancePlatform\finance_platform.db
```

卸载方式：

- 通过 Windows 设置 > 应用 > 已安装的应用卸载。
- 或从开始菜单选择 `Uninstall FinancePlatform`。
- 卸载默认保留 `%LOCALAPPDATA%\FinancePlatform` 用户数据；卸载结束时会询问是否删除用户数据。

Windows 安全提示：

- 未签名安装包可能触发 Microsoft Defender SmartScreen 提示，这是 Windows 对未知发布者的常见保护机制。
- 生产发布建议使用代码签名证书对安装包和 exe 签名。
- 请从可信发布页下载安装包，避免运行来源不明的 exe。

## Portable ZIP 发布

如果需要 GitHub Releases 免安装包，可以生成 portable zip：

```powershell
.\package_portable.ps1
```

生成文件：

```text
release\FinancePlatform_Portable_v1.0_Windows_x64.zip
```

用户解压后运行：

```text
FinancePlatform.exe
```

portable 版本同样把用户数据保存到 `%LOCALAPPDATA%\FinancePlatform`，不会写入解压目录。

## 导入导出 Import / Export

- 导入参数：支持 CSV、JSON、Excel。CSV 建议两列：`key,value`，key 对应模块字段名，例如 `spot,100`。
- 导出结果：支持 CSV、JSON、Excel。
- 导出图表：支持 PNG、PDF、SVG。

## 常见问题 FAQ

### 图表中文乱码 / Chinese text shows as boxes

程序启动时会优先查找并配置以下字体：Microsoft YaHei、SimHei、Noto Sans CJK、Source Han Sans。图表配置位于：

```text
finance_platform/charts/matplotlib_config.py
```

同时已设置：

```python
matplotlib.rcParams["axes.unicode_minus"] = False
```

用于避免坐标轴负号乱码。如果目标机器缺少中文字体，请安装 Microsoft YaHei、SimHei 或 Noto Sans CJK。

### 打包失败 / PyInstaller build failed

先确认依赖已安装并能直接运行：

```powershell
python main.py
```

如果 pandas/openpyxl 或 matplotlib hook 报错，升级 PyInstaller：

```powershell
python -m pip install --upgrade pyinstaller
```

### 依赖安装失败 / Dependency install failed

Python 3.11 或 3.12 的科学计算 wheel 通常更稳定。若 QuantLib-Python 或 py_vollib 安装失败，可以先不安装 optional-requirements，第一版核心计算不依赖可选库。

### 利率输入口径 / Rate convention

输入框支持 `0.05` 或 `5%`。请确保利率和期数口径一致，例如月利率配月期数，年利率配年期数。
