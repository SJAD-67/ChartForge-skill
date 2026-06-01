# ChartForge — 论文图表自动生成桌面应用

## 1. 概述

ChartForge 是一款面向学术论文写作的桌面图表生成工具。用户导入 CSV/Excel 数据，选择图表类型、调整样式参数，实时预览并导出论文级高清静态图片（PNG/SVG/TIFF/PDF）。目标用户为生态环境评价方向的学术研究者。

## 2. 技术方案

- **语言**: Python 3.10+
- **GUI 框架**: PyQt6
- **数据处理**: pandas
- **图表渲染**: matplotlib + seaborn
- **Excel 读取**: openpyxl
- **打包发布**: PyInstaller（单文件 .exe，~80-120MB）

## 3. 架构

三层结构：

```
GUI 层 (PyQt6)
  ↕ 信号/槽
业务逻辑层 (Python)
  ↕ 函数调用
渲染导出层 (matplotlib/seaborn)
```

### 核心模块

| 模块 | 文件 | 职责 |
|------|------|------|
| DataLoader | `core/data_loader.py` | CSV/Excel 解析、编码检测、列名识别、缺失值处理 |
| ChartBuilder | `core/chart_builder.py` | 13 种图表构建，接收 DataFrame + 配置 → Figure |
| StyleManager | `core/style_manager.py` | 配色方案、字体管理、网格样式、图例位置 |
| TemplateEngine | `core/template.py` | 图表配置的保存/加载/管理（JSON 格式） |
| ExportEngine | `core/exporter.py` | 多格式导出（PNG/SVG/TIFF/PDF），DPI/尺寸控制 |
| ConfigManager | `core/config_manager.py` | 用户偏好、最近文件列表、窗口布局持久化 |

### GUI 模块

| 模块 | 文件 | 职责 |
|------|------|------|
| MainWindow | `app/main_window.py` | 主窗口组装，菜单栏，状态栏 |
| DataPanel | `app/data_panel.py` | 左侧面板：文件拖拽区、列名展示、坐标轴映射 |
| PreviewPanel | `app/preview_panel.py` | 中间面板：matplotlib Figure 嵌入 PyQt，实时刷新 |
| ConfigPanel | `app/config_panel.py` | 右侧面板：图表类型选择、配色、标注、导出设置 |
| Toolbar | `app/toolbar.py` | 顶部工具栏：导入/导出/模板操作 |

## 4. UI 布局

三栏式设计，从左到右的自然工作流：

```
┌── 菜单栏 + 工具栏 ──────────────────────────────────┐
│ 导入数据 | 保存模板 | 加载模板 |          导出图片   │
├──────────┬────────────────────┬────────────────────┤
│ 数据面板  │    图表预览区       │   图表配置面板      │
│ (220px)  │    (自适应)        │   (280px)          │
│          │                   │                    │
│ 📂拖入区 │   📈 实时渲染      │ 图表类型 (13种)     │
│ 列名列表 │                   │ 配色方案            │
│ 轴映射   │                   │ 标注设置            │
│          │                   │ 导出设置            │
├──────────┴────────────────────┴────────────────────┤
│ 🟢 状态栏                                            │
└────────────────────────────────────────────────────┘
```

## 5. 图表类型

### 时空变化类
- 折线图（单线/多线）
- 面积图（单面积/堆叠面积）

### 统计对比类
- 柱状图（单系列）
- 分组柱状图
- 堆叠柱状图
- 箱线图
- 小提琴图
- 雷达图
- 环图

### 相关性分析类
- 散点图
- 气泡图
- 热力图（相关系数矩阵）

### 综合展示类
- 组合图（折线+柱状叠加，支持双 Y 轴）

## 6. 数据流

```
CSV/Excel → pandas DataFrame → ChartBuilder → matplotlib Figure → 导出文件
                 ↕                    ↕
          DataLoader 配置      StyleManager / 用户参数
```

用户拖入文件 → DataLoader 解析并展示列名 → 用户映射 X/Y/分组轴 → 选择图表类型 → ChartBuilder 渲染 → PreviewPanel 实时显示 → 用户调整样式参数 → 实时刷新 → 导出高清图片。

参数变更通过 debounce（300ms）机制避免频繁重绘。

## 7. 导出规格

- **格式**: PNG, SVG, TIFF, PDF
- **DPI**: 300（默认）/ 600 / 1200
- **尺寸**: 用户自定义宽高（cm/inch），默认 15×10 cm
- **字体**: 支持中文（宋体/黑体）和英文（Times New Roman/Arial）
- **颜色空间**: RGB（PNG/SVG 支持 RGBA 透明背景）

## 8. 错误处理

- 文件解析失败：提示具体错误（编码问题/格式不支持/空文件）
- 列映射不完整：按钮置灰 + 红色提示
- 渲染异常：捕获 matplotlib 异常，显示错误信息而非崩溃
- 导出路径无效：弹出警告对话框
- 所有异常记录到日志文件（`~/.chartforge/logs/`）

## 9. 测试策略

- **单元测试**: DataLoader 各格式解析、ChartBuilder 每种图表类型、Exporter 各输出格式
- **集成测试**: 完整链路（CSV 导入 → 配置 → 导出 PNG）
- **测试数据**: `tests/fixtures/` 提供模拟 CSV 数据
- **目标覆盖率**: 核心模块 > 80%

## 10. 项目结构

```
chartforge/
├── main.py                # 入口
├── app/                   # GUI 层
│   ├── main_window.py
│   ├── data_panel.py
│   ├── preview_panel.py
│   ├── config_panel.py
│   └── toolbar.py
├── core/                  # 业务逻辑层
│   ├── data_loader.py
│   ├── chart_builder.py
│   ├── style_manager.py
│   ├── template.py
│   ├── exporter.py
│   └── config_manager.py
├── resources/
│   ├── templates/         # 内置模板 JSON
│   └── fonts/             # 中文字体
├── tests/
│   ├── fixtures/          # 测试用 CSV 数据
│   ├── test_data_loader.py
│   ├── test_chart_builder.py
│   └── test_exporter.py
└── requirements.txt
```

## 11. 不包含的功能（明确的边界）

- 遥感影像（TIF）直接处理
- 在线数据源/API 获取
- 多用户协作
- 实时数据更新
- 3D 图表
