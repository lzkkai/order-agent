from __future__ import annotations

import re

from agent_order.tools.create_order import create_order
from agent_order.tools.track import track_shipment


_TRACK_RE = re.compile(
    r"(查询|查)\s*(订单|运单)?\s*#?([A-Za-z0-9\-]+).*(轨迹|状态|物流|运输)", re.I
)
_CREATE_RE = re.compile(
    r"(创建|新建|下单).*(从(?P<o>[^到]+)到(?P<d>[^，,的]+))", re.I
)


def _try_track(text: str) -> bool:
    m = _TRACK_RE.search(text)
    if not m:
        return False
    query = m.group(3)
    res = track_shipment(query=query)
    print(res)
    return True


def _try_create(text: str) -> bool:
    m = _CREATE_RE.search(text)
    if not m:
        return False
    origin = m.group("o").strip()
    destination = m.group("d").strip()

    pieces = 1
    weight_kg = 1.0
    item_name = "未知物品"

    pieces_m = re.search(r"(\d+)\s*件", text)
    if pieces_m:
        pieces = int(pieces_m.group(1))
    weight_m = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(kg|KG|公斤)", text)
    if weight_m:
        weight_kg = float(weight_m.group(1))
    item_m = re.search(r"(物品|货物|品名)\s*[:：]?\s*([^\s，,]+)", text)
    if item_m:
        item_name = item_m.group(2).strip()

    res = create_order(
        origin=origin,
        destination=destination,
        pieces=pieces,
        weight_kg=weight_kg,
        item_name=item_name,
    )
    print(res)
    return True


def main() -> None:
    print("Demo CLI（无 LLM）：输入示例：")
    print("- 查询订单 #12345 的运输状态")
    print("- 创建从深圳到洛杉矶的新货运单，1件，1.5kg，物品：手机壳")
    print("输入 exit 退出。\n")

    while True:
        try:
            text = input("> ").strip()
        except EOFError:
            return
        if text.lower() in {"exit", "quit"}:
            return
        if _try_track(text) or _try_create(text):
            continue
        print({"status": "error", "message": "未识别请求。请尝试：查询订单 #xxx 的状态 / 创建从A到B的新货运单"})


if __name__ == "__main__":
    main()

