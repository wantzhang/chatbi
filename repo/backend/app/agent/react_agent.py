from typing import Optional, Dict
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import ChatPromptTemplate
from ..llm.provider import get_chat_model
from .tools import build_tools
import time


def get_agent(retriever=None) -> AgentExecutor:
    llm = get_chat_model()
    tools = build_tools(retriever)
    prompt = ChatPromptTemplate.from_template(
        "You are an agent. Use tools when helpful. Answer clearly."
    )
    # lightweight planner-executor for deterministic tool routing
    return PlannerExecutor(llm, tools, prompt)


class PlannerExecutor:
    def __init__(self, llm, tools, prompt) -> None:
        self.llm = llm
        self.tools = {t.name: t for t in tools}
        self.prompt = prompt

    def invoke(self, inputs: Dict[str, str]):
        q = inputs.get("input", "")
        plan = self._plan(q)
        out = ""
        for step in plan:
            name = step["tool"]
            arg = step["arg"]
            fn = self.tools.get(name)
            if not fn:
                continue
            start = time.time()
            res = fn.run(arg)
            dur = (time.time() - start) * 1000
            out += f"[{name} {int(dur)}ms]\n{res}\n"
        if not plan:
            msgs = self.prompt.format_messages()
            out = self.llm.invoke([*msgs,]).content
        return {"output": out}

    def _plan(self, q: str):
        ql = q.lower()
        steps = []
        if any(k in ql for k in ["sql", "查询", "query"]):
            steps.append({"tool": "sql_gen", "arg": q})
        if any(k in ql for k in ["口径", "指标", "metric"]):
            steps.append({"tool": "metric_explain", "arg": q})
        if "doc_search" in self.tools and not steps:
            steps.append({"tool": "doc_search", "arg": q})
        return steps
