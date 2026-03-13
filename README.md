# Logistics ADK Agent（Mock API）

本仓库实现了一个基于 **Google ADK (Agent Development Kit)** 的物流智能体示例：它通过“工具（Tools）”与物流 API 交互，完成典型工作流，例如：

- 查询订单/运单的运输轨迹（Track）
- 创建一票从起运地到目的地的新货运单（Create Order）

由于未提供真实 API 凭证，本项目 **严格按照接口文档的字段语义** 做了 **可替换的 Mock 实现**：工具层的接口形状保持稳定，后续只需要将 `MockLogisticsApi` 替换为真实 HTTP 客户端即可。

---

## 目录结构

```
agent-order/
  logistics_agent/           # ADK agent 工程目录（adk run 直接运行）
    agent.py                 # root_agent 定义（ADK 入口）
    __init__.py
  src/agent_order/           # 业务代码（可测试/可复用）
    tools/                   # ADK Tools（对外暴露的能力）
    logistics_api/           # 物流 API 抽象 + Mock 实现
    models.py                # Pydantic 数据模型（输入/输出）
    errors.py                # 领域错误与可解释的异常
    demo_cli.py              # 无 LLM 时的本地演示（规则路由）
  .env.example
  requirements.txt
```

---

## 快速开始（Windows / PowerShell）

> 如果你在 Windows 终端看到中文乱码，先执行：
>
> ```powershell
> chcp 65001
> $env:PYTHONUTF8=1
> ```

### 1) 创建虚拟环境并安装依赖

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

### 2) （可选）配置 Gemini API Key 以运行真正的 ADK 对话

将 `.env.example`（或 `logistics_agent/.env.example`）复制为 `.env` 并填入：

```powershell
Copy-Item .env.example .env
```

> 变量名与 ADK Quickstart 一致：`GOOGLE_API_KEY`

### 3) 运行方式 A：用 ADK CLI 运行（推荐）

在仓库根目录执行：

```powershell
adk run logistics_agent
```

示例输入：

- `查询订单 #12345 的运输状态`
- `创建从深圳到洛杉矶的新货运单，1件，1.5kg，物品：手机壳`

### 4) 运行方式 B：无 Key 也可跑的演示（规则路由）

```powershell
python -m agent_order.demo_cli
```

---

## 设计思路（简洁版）

### 工具与智能体分层

- **Agent（`logistics_agent/agent.py`）**：只负责“如何使用工具”的指令与编排，不直接写业务逻辑。
- **Tools（`src/agent_order/tools/`）**：对外暴露稳定的函数签名（面向智能体），做输入校验、错误转换、返回结构化结果。
- **Logistics API 抽象（`src/agent_order/logistics_api/`）**：提供 `LogisticsApi` 接口；当前使用 `MockLogisticsApi` 模拟响应，未来可替换为真实 HTTP 实现。

### 为什么用 Pydantic

物流下单字段很多，边界情况多（缺字段、类型不对、长度超限、枚举值非法等）。Pydantic 能让：

- 输入在进入 Mock/真实 API 前就被校验（更接近生产）
- 工具输出结构化，便于 LLM 进行后续推理/总结

### Mock 策略

- **创建运单**：生成 `systemnumber / waybillnumber`，并把订单落到内存数据库中。
- **查询轨迹**：返回一组模拟扫描事件（可根据当前时间推进），不存在的单号返回可解释错误。

---

## 如何替换为真实 API

1. 新增 `HttpLogisticsApi`（使用 `httpx` 或 `requests`）实现 `LogisticsApi`。
2. 在工具层将 `get_api()` 从 `MockLogisticsApi` 切换到 `HttpLogisticsApi`。
3. 将鉴权 `authorization.code/token` 从环境变量读取并注入请求。

---

## 备注

- API 文档中列出了大量查询类接口（币别、渠道、清关方式等）。本实现优先覆盖面试题里最能体现工作流与工具化的两条：**创建运单 / 查询轨迹**，并保留了扩展点（后续增加更多工具只需新增函数并注册到 `tools=[...]`）。

---

## 提交到 GitHub（创建新仓库）

在 GitHub 上新建一个空仓库后，在本地仓库根目录执行：

```powershell
git init
git add .
git commit -m "Initial commit: ADK logistics agent (mock API)"
git branch -M main
git remote add origin <你的仓库地址>
git push -u origin main
```

