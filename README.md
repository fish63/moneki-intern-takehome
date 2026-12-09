# Moneki.ai 经营看板与知识库问答服务

## 1. 项目简介

本项目是一个基于 Python 的经营数据查询与知识库检索服务，面向连锁餐饮品牌的日常运营场景。

服务主要包含两类能力：

- **经营数据查询**：从 POS 数据中清洗销售记录，并提供经营指标统计。
- **知识库检索**：加载公司内部文档，构建检索索引，根据用户问题检索相关内容。

本项目主要针对原有服务中的数据清洗、指标计算、知识库加载、文本分块、中文分词和检索匹配等问题进行了排查与修复。

## 2. 项目环境

- Python 3.12
- SQLite
- FastAPI
- pytest
- jieba

## 3. 项目结构

```text
项目根目录/
├── data/                  # POS 数据
├── knowledge_base/        # 公司知识库文档
├── docs/                  # API 契约
├── eval/                  # 公开评测题库与评测脚本
├── starter/
│   ├── kbqa/              # 服务核心代码
│   ├── tests/             # 测试
│   ├── requirements.txt   # Python 依赖
│   ├── Makefile           # 常用开发命令
│   └── ...
├── README.md
└── DEBUG_LOG.md
```

## 4. 环境安装

需要 Python 3.12。

### Windows PowerShell

在项目根目录执行：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r .\starter\requirements.txt
```

### Linux / macOS

在项目根目录执行：

```bash
cd starter
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 5. 数据清洗与知识库索引重建

每次更换数据或知识库后，都需要重新执行重建命令。

### Windows PowerShell

在项目根目录执行：

```powershell
cd starter
python -m kbqa.rebuild
```

### Linux / macOS

在项目根目录执行：

```bash
cd starter
make rebuild
```

重建过程会读取项目中的数据和知识库文件，生成清洗后的 SQLite 数据表与知识库检索索引。

## 6. 启动服务

重建完成后，在 `starter/` 目录下执行：

### Windows PowerShell

```powershell
python -m uvicorn kbqa.server:app --host 127.0.0.1 --port 8000
```

### Linux / macOS

```bash
make run
```

服务默认运行在：

`http://localhost:8000`

## 7. 运行测试

在 `starter/` 目录下执行：

```bash
python -m pytest tests -q
```

## 8. 运行公开评测

保持服务运行，另开一个终端，在项目根目录执行：

```bash
python eval/run_eval.py --base-url http://localhost:8000 --questions eval/public_questions.jsonl
```

本轮公开评测结果：

**22 / 22，得分率 100%。**

## 9. 本轮主要修复内容

- 修复销售数据重复记录判断逻辑，避免将同一订单中的不同商品记录误判为重复。
- 修复经营指标 SQL 统计逻辑，按照退款和订单口径计算指标。
- 修复知识库索引构建时文档分块丢失的问题。
- 扩展知识库文件加载格式，支持 Markdown、TXT 和 HTML。
- 优化中文分词与关键词保护，提高知识库检索效果。
- 修复健康检查中的知识库文档数量统计。
- 优化中英文商品别名匹配逻辑。

具体问题定位、验证过程、修复记录和回归测试见根目录 `DEBUG_LOG.md`。

## 10. 说明

本项目不将公开题目的答案、固定经营数字或知识库文档内容写死在代码中。数据和知识库发生变化后，应先执行重建命令，再启动服务。