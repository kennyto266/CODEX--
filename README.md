# AI Agent 量化交易系统 - 多智能体协作平台

一个基于多智能体协作的量化交易系统，集成了**真实香港政府数据**、**非价格技术指标**、**多进程参数优化**、回测引擎、实时监控和Telegram机器人等功能模块。

## 🚀 核心亮点

### 🏆 最新突破 - 非价格参数优化系统
- **真实数据源**: 整合11个香港政府数据源（HIBOR、GDP、零售销售等）
- **技术指标转换**: 将非价格数据转换为81种技术指标组合（EMA、SMA、RSI、MACD等）
- **全参数测试**: 支持5-300范围内所有阈值的多进程并行测试
- **高性能计算**: 专为AMD 9950X3D等高性能CPU优化的多进程架构
- **精确风险评估**: 使用3%无风险利率的夏普比率计算和最大回撤分析

## 系统架构

### 核心组件

1. **非价格参数优化系统** 🆕 - 基于真实香港政府数据的多进程参数优化
2. **多智能体系统** - 7个专业AI Agent协作处理量化交易
3. **真实数据适配器** - 香港政府数据源（HIBOR、GDP、贸易统计等）
4. **技术指标引擎** - 非价格数据转换为RSI、MACD、布林带等技术指标
5. **多进程回测引擎** - 支持大规模参数并行测试的回测系统
6. **实时监控** - WebSocket实时数据推送和性能监控
7. **Telegram集成** - 通过机器人接收交易信号和系统状态
8. **Web仪表板** - 可视化界面展示系统状态和交易决策

### 核心特性

- **🔄 完整工作流**: 真实数据收集 → 技术指标转换 → 交易信号生成 → 批量回测验证
- **⚡ 多进程优化**: ProcessPoolExecutor架构，充分利用多核CPU性能
- **📊 智能参数搜索**: 全覆盖参数空间测试（5,10,15,...,300）
- **🎯 精确风险管理**: 集成修正夏普比率和最大回撤计算
- **🇭🇰 本土化数据**: 专门针对香港市场的政府数据和HSI成分股
- **💎 专业指标**: 支持81种非价格技术指标组合
- **🌐 用户友好**: 提供Web界面和Telegram机器人交互

## 🚀 快速开始

### 环境要求

- **Python 3.10+** (推荐3.10或3.11)
- **Windows 10/11** (当前版本针对Windows优化，支持多进程)
- **PowerShell 5.1+**
- **高性能CPU** (推荐AMD 9950X3D或类似多核处理器)

### 🎯 非价格参数优化系统 - 快速体验

1. **快速参数测试** (推荐首次使用)
```bash
# 测试关键参数组合 (8个阈值，约3-5分钟)
python test_multiprocess_nonprice_parameter.py
```

2. **完整参数优化** (高性能CPU推荐)
```bash
# 测试所有参数组合 (60个阈值，需要30分钟-2小时)
python multiprocess_nonprice_parameter_backtest.py
```

3. **查看分析报告**
```bash
# 查看最新生成的报告
type nonprice_parameter_report_*.md
```

### 📋 完整安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd CODEX--
```

2. **创建虚拟环境**
```bash
python -m venv .venv310
.venv310\Scripts\activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境**
```bash
# 创建环境配置文件
copy .env.example .env
# 编辑 .env 文件，配置API密钥和数据源
notepad .env
```

5. **数据准备**
```bash
# 扩展HIBOR数据（如果需要）
python extend_hibor_data.py

# 采集最新的香港政府数据
python gov_crawler\execute_real_scrape.py
```

6. **启动系统**
```bash
# 方式1: 非价格参数优化系统
python test_multiprocess_nonprice_parameter.py

# 方式2: 完整系统模式
python run_full_dashboard.py

# 方式3: 简单仪表板
python simple_web_dashboard.py

# 方式4: 使用脚本启动
.\scripts\start_server.ps1
```

### 🔧 高性能配置 (可选)

为了获得最佳性能，建议进行以下优化：

```bash
# 设置Python进程优先级
wmic process where name="python.exe" CALL setpriority "high priority"

# 配置环境变量优化多进程性能
set PYTHONOPTIMIZE=1
set OMP_NUM_THREADS=1
```

### 📊 验证安装

运行以下命令验证系统是否正常工作：

```bash
# 测试多进程功能
python -c "import multiprocessing; print(f'CPU核心数: {multiprocessing.cpu_count()}')"

# 验证数据源连接
python quick_test_hkma.py

# 检查技术指标计算
python test_non_price_indicators.py
```

### 开发环境设置

```bash
# 安装开发依赖
pip install -r requirements-dev.txt

# 设置代码格式化
pre-commit install

# 运行测试
pytest tests/
```

## 项目结构

```
CODEX--/
├── 📊 非价格参数优化系统
│   ├── multiprocess_nonprice_parameter_backtest.py  # 核心多进程回测引擎
│   ├── test_multiprocess_nonprice_parameter.py     # 关键参数测试工具
│   ├── extend_hibor_data.py                        # HIBOR数据扩展工具
│   └── nonprice_parameter_report_*.md              # 生成的分析报告
├── 🏛️ 香港政府数据源
│   ├── gov_crawler/                               # 政府数据爬虫
│   │   ├── real_data/                             # 真实政府数据存储
│   │   ├── poc_data_scraper.py                    # 数据采集器
│   │   └── chrome_mcp_scraper.py                  # Chrome MCP数据抓取
│   └── hkma_economic_data/                        # HKMA经济数据
├── 🔧 多进程回测架构
│   ├── multiprocess_grid_backtest_all.py          # 原始多进程网格回测
│   ├── ultimate_nonprice_parameter_optimizer.py   # 参数优化器
│   └── acceleration_manager.py                    # 性能加速管理器
├── 🤖 AI Agent系统
│   ├── src/agents/                                # AI Agent实现
│   ├── src/core/                                  # 核心模块
│   └── src/strategy_management/                   # 策略管理
├── 📱 用户界面
│   ├── frontend/                                  # React前端界面
│   ├── src/dashboard/                             # Web仪表板
│   └── src/telegram/                              # Telegram机器人
├── 🧪 测试与验证
│   ├── tests/                                     # 完整测试套件
│   │   ├── integration/                           # 集成测试
│   │   ├── performance/                           # 性能测试
│   │   └── data_adapters/                         # 数据适配器测试
│   └── test_*.py                                  # 快速测试脚本
├── 📚 文档与配置
│   ├── docs/                                      # 文档目录
│   ├── config/                                    # 配置文件
│   ├── requirements.txt                           # Python依赖
│   └── CLAUDE.md                                  # 项目说明文档
└── 📈 分析报告
    ├── *_COMPLETION_REPORT.md                     # 完成报告
    ├── *_ANALYSIS_*.json                          # 详细分析数据
    └── ultimate_optimization_results/             # 优化结果存储
```

## 配置说明

系统支持通过环境变量进行配置，主要配置项包括：

- **API配置**: `API_HOST`, `API_PORT`
- **Telegram配置**: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
- **数据源配置**: `DATA_SOURCE_URL`, `DATA_API_KEY`
- **回测配置**: `RISK_FREE_RATE`, `MAX_POSITION_SIZE`

详细配置请参考 `env.example` 文件。

## 🎯 主要功能

### 1. 🏆 非价格参数优化系统 (最新功能)
- **完整工作流**: 香港政府数据收集 → 技术指标转换 → 交易信号生成 → 批量回测验证
- **真实数据源**: 11个香港政府数据源（HIBOR、GDP、零售销售、贸易数据等）
- **技术指标引擎**: 81种非价格技术指标组合（RSI、MACD、布林带、KDJ、CCI、ADX、ATR等）
- **全参数测试**: 支持5-300范围内每个阈值的多进程并行测试
- **高性能计算**: ProcessPoolExecutor架构，充分利用AMD 9950X3D等CPU性能
- **智能分析**: 自动生成Sharpe Ratio排名、最大回撤分析和参数洞察报告

### 2. 🔧 多进程回测架构
- **并行处理**: 基于 `multiprocess_grid_backtest_all.py` 的成熟多进程架构
- **内存优化**: 分批处理避免内存溢出，支持大规模参数搜索
- **容错机制**: 完善的异常捕获和重试机制
- **性能监控**: 实时CPU使用率和任务进度监控
- **结果缓存**: 避免重复计算，提高执行效率

### 3. 🏛️ 香港政府数据集成
- **HIBOR利率**: 香港银行同业拆息率（隔夜、1月、3月、6月、12月）
- **GDP数据**: 名义GDP、同比增长率、三大产业构成
- **零售销售**: 总销售额、服装、超市、餐饮、电子产品等分类数据
- **贸易统计**: 进口、出口、贸易平衡数据
- **访客数据**: 访港旅客总数、内地访客、增长率
- **其他指标**: 物业市场、交通流量、MTR客流、边境通关等

### 4. 🤖 AI Agent系统
- 7个专业AI Agent协同工作
- 实时消息传递和状态同步
- 智能决策和风险控制
- 策略生成和优化建议

### 5. 📊 高级回测引擎
- **修正夏普比率**: 使用3%无风险利率的精确计算公式
- **最大回撤分析**: 详细的回撤周期和恢复时间分析
- **风险指标**: 胜率、年化收益率、波动率等多维度评估
- **批量回测**: 支持多股票同时回测，快速验证策略有效性

### 6. 📱 用户界面
- **Web仪表板**: 实时系统状态监控、交易信号可视化、性能指标展示
- **Telegram集成**: 交易信号推送、系统状态通知、远程控制命令
- **React前端**: 现代化响应式界面，支持移动端访问

### 7. 🧪 完整测试体系
- **单元测试**: 每个组件的独立功能测试
- **集成测试**: 端到端工作流测试
- **性能测试**: 多进程性能和内存使用测试
- **回归测试**: 确保新功能不影响现有稳定性

## 监控和日志

- **日志系统**: 基于Python logging模块，支持文件和控制台输出
- **性能监控**: 集成Prometheus和Grafana
- **错误追踪**: 集成Sentry错误监控

## 测试

```bash
# 运行单元测试
pytest tests/unit/

# 运行集成测试
pytest tests/integration/

# 运行性能测试
pytest tests/performance/

# 生成测试覆盖率报告
pytest --cov=src tests/
```

## 文档

- [API文档](docs/api_reference.md)
- [用户指南](docs/user_guide.md)
- [开发指南](docs/developer_guide.md)

## 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

- 项目维护者: 港股量化交易团队
- 邮箱: contact@hk-quant-team.com
- 项目链接: [https://github.com/hk-quant-team/hk-quant-ai-agents](https://github.com/hk-quant-team/hk-quant-ai-agents)
