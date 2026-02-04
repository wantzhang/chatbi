from typing import Any, Dict, List
from langchain.tools import Tool


_metric_dict = {
    "订单数": "按订单粒度计数，排除取消单",
    "GMV": "订单金额合计，含优惠不含退款",
}


def gen_sql(nl: str) -> str:
    return f"SELECT metric, dimension, time FROM table WHERE query='{nl}' LIMIT 100"


def explain_metric(name: str) -> str:
    return _metric_dict.get(name, "未知指标")


def doc_search(query: str, retriever) -> str:
    docs = retriever.get_relevant_documents(query)
    return "\n".join([d.page_content[:200] for d in docs])


def build_tools(retriever=None) -> List[Tool]:
    tools: List[Tool] = []
    tools.append(Tool(name="sql_gen", func=safe_wrap(gen_sql), description="生成查询SQL"))
    tools.append(Tool(name="metric_explain", func=safe_wrap(explain_metric), description="解释指标口径"))
    if retriever is not None:
        tools.append(
            Tool(
                name="doc_search",
                func=safe_wrap(lambda q: doc_search(q, retriever)),
                description="检索文档片段",
            )
        )
    return tools

def safe_wrap(fn):
    def _inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            return f"tool_error: {type(e).__name__}"
    return _inner
