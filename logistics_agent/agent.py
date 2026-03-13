from __future__ import annotations

from google.adk.agents.llm_agent import Agent

from agent_order.tools.create_order import create_order
from agent_order.tools.track import track_shipment


root_agent = Agent(
    model="gemini-3-flash-preview",
    name="logistics_root_agent",
    description="通过工具与物流系统交互：创建运单、查询轨迹。",
    instruction=(
        "你是一个物流助手。你必须优先使用工具来完成用户请求。\n"
        "\n"
        "能力：\n"
        "- 当用户要创建货运单/下单时，使用 create_order。\n"
        "- 当用户要查询订单/运单状态、轨迹、物流进度时，使用 track_shipment。\n"
        "\n"
        "约束：\n"
        "- 如果用户没有提供足够信息（例如起运地/目的地/件数/重量），请先追问缺失字段。\n"
        "- 若工具返回错误，先用简洁中文解释原因，并给出下一步建议。\n"
        "- 输出给用户的最终答复要把关键信息结构化呈现（单号、状态、最新节点时间/地点）。"
    ),
    tools=[create_order, track_shipment],
)

