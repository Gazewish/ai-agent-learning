"""
Week 1 Day 1 核心实战：C struct vs Python Pydantic + DeepSeek 大模型 API 调用

学习重点（边敲/边读代码边体会与 C 语言的差异）：
1. C 语言的 `struct` 只管内存布局，不管字段合法性（你把 day 赋成 10 或 -99，编译器照样通过）。
2. Python 的 `Pydantic BaseModel` 相当于「自带运行时边界检查 + 自动 JSON 序列化/反序列化」的超级 struct。
3. `httpx.Client` 用 `with` 上下文管理器包裹，类似 C 里强制自动调用 close()/free()，避免连接泄漏。

执行步骤：
- 第一步（无 API Key 也能跑）：
    python week01-python-llm/week1_llm_client.py
- 第二步（故意制造非法数据，观察 ValidationError）：
    把 main() 里的 day=1 改成 day=10，或把 hours=5.5 改成 hours="abc"，再运行一次！
- 第三步（配置 DeepSeek API Key 跑通完整调用）：
    $env:LLM_API_KEY="YOUR_SECRET_HERE"
    python week01-python-llm/week1_llm_client.py
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import httpx
from pydantic import BaseModel, Field, ValidationError

# =============================================================================
# 1. 数据契约定义（对比 C 语言的 struct）
# =============================================================================
# 在 C 里你可能会写：
#   typedef struct {
#       int day;           // 无法自动约束 1 <= day <= 7
#       char topic[128];   // 还得操心缓冲区溢出和内存释放
#       double hours;      // 无法自动阻止非法值
#   } StudyTask;
#
# 在 Python + Pydantic 中，直接声明类型 + 约束，非法数据会在入口被立刻拦下：


class StudyTask(BaseModel):
    day: int = Field(..., ge=1, le=7, description="周内第几天，严格限制在 1~7")
    topic: str = Field(..., min_length=2, description="当日核心主题")
    hours: float = Field(..., gt=0, le=12, description="投入时长（小时），必须 > 0 且 <= 12")
    deliverable: str = Field(..., description="当日必须跑通的代码或产物")


class WeeklyPlan(BaseModel):
    week: int = Field(..., ge=1, le=12)
    learner_background: str
    tasks: list[StudyTask]

    def total_hours(self) -> float:
        # self 等价于 C 里传给成员函数的结构体指针 (WeeklyPlan *self)
        return sum(task.hours for task in self.tasks)


class LLMResult(BaseModel):
    model: str
    reply: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


# =============================================================================
# 2. 原生 HTTP 调用大模型（OpenAI 兼容协议，默认指向 DeepSeek）
# =============================================================================


def call_deepseek_chat(
    prompt: str,
    api_key: str,
    base_url: str = "https://api.deepseek.com/v1",
    model: str = "deepseek-chat",
) -> LLMResult:
    """用 httpx 发送标准 POST JSON 请求调用大模型接口。"""
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "temperature": 0.3,
        "messages": [
            {
                "role": "system",
                "content": "你是一位擅长用 C 语言类比讲解 Python 与 AI 工程的资深技术导师，回答简洁实用。",
            },
            {"role": "user", "content": prompt},
        ],
    }

    # with 上下文管理器：退出缩进块时自动关闭底层 TCP 连接池
    with httpx.Client(timeout=30.0) as client:
        response = client.post(url, headers=headers, json=payload)
        # 如果 HTTP 状态码是 4xx / 5xx，立刻抛出异常（替代 C 里检查 ret < 0）
        response.raise_for_status()
        data = response.json()

    usage = data.get("usage", {})
    return LLMResult(
        model=data.get("model", model),
        reply=data["choices"][0]["message"]["content"],
        prompt_tokens=usage.get("prompt_tokens", 0),
        completion_tokens=usage.get("completion_tokens", 0),
        total_tokens=usage.get("total_tokens", 0),
    )


# =============================================================================
# 3. 主入口：先验证 Pydantic，再检测环境变量决定是否发真实请求
# =============================================================================


def main() -> None:
    print("=== [前半段] 验证 Pydantic 强类型数据模型 ===")

    try:
        # 【动手实验区】待会儿试着把 day=1 改成 day=10，或把 hours=5.5 改成 "abc"，
        # 重新运行，亲眼看看 Pydantic 是如何拦截脏数据的！
        plan = WeeklyPlan(
            week=1,
            learner_background="C语言基础转Python与AI应用开发",
            tasks=[
                StudyTask(
                    day=1,
                    topic="C转Python语法速通 + Pydantic + 首个LLM调用",
                    hours=5.5,
                    deliverable="day1_warmup.py + week1_llm_client.py",
                ),
                StudyTask(
                    day=2,
                    topic="模块化拆包 + .env配置 + 日志 + 指数退避重试",
                    hours=5.5,
                    deliverable="llm_client/ 工程包",
                ),
                StudyTask(
                    day=3,
                    topic="asyncio异步并发 + httpx.AsyncClient批量限流",
                    hours=5.5,
                    deliverable="串行 vs 并发耗时实测报告",
                ),
            ],
        )
    except ValidationError as exc:
        print("\n[拦截成功] Pydantic 发现了非法数据，阻止脏数据进入后续逻辑：")
        print(exc)
        return

    print(f"第 {plan.week} 周高强度任务清单（示例前 {len(plan.tasks)} 天，共 {plan.total_hours():.1f} 小时）：")
    for task in plan.tasks:
        print(f"  - Day {task.day} ({task.hours}h): {task.topic} -> 交付物：{task.deliverable}")

    print("\n=== [后半段] 调用 DeepSeek 大模型 API ===")
    api_key = os.getenv("LLM_API_KEY", "").strip()
    base_url = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1").strip()
    model = os.getenv("LLM_MODEL", "deepseek-chat").strip()

    if not api_key:
        print("当前未检测到环境变量 LLM_API_KEY，已跳过真实 API 调用（前半段 Pydantic 验证已通过！）。")
        print("如需跑通完整调用，请在 PowerShell 终端运行：")
        print('  $env:LLM_API_KEY="YOUR_SECRET_HERE"')
        print("  python week01-python-llm\\week1_llm_client.py")
        return

    prompt = (
        "请用 3 条极简对比，向有 C 语言基础的同学解释：为什么在 AI 应用开发里要大量使用 Pydantic 和 JSON Schema？"
    )
    print(f"正在调用模型 {model} ...")

    try:
        result = call_deepseek_chat(prompt=prompt, api_key=api_key, base_url=base_url, model=model)
    except httpx.HTTPStatusError as exc:
        print(f"API 返回 HTTP 错误（状态码 {exc.response.status_code}）：{exc.response.text}")
        return
    except httpx.RequestError as exc:
        print(f"网络请求失败，请检查网络或 BASE_URL：{exc}")
        return

    print("\n调用成功！模型回复：")
    print("-" * 60)
    print(result.reply)
    print("-" * 60)
    print(
        f"Token 统计：输入 {result.prompt_tokens} + 输出 {result.completion_tokens} = 总计 {result.total_tokens}"
    )

    # 导出结构化结果到当前脚本同目录的 week1_output.json
    output_path = Path(__file__).parent / "week1_output.json"
    output_data = {
        "plan": plan.model_dump(),
        "llm_result": result.model_dump(),
    }
    output_path.write_text(json.dumps(output_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n结果已写入：{output_path}")


if __name__ == "__main__":
    main()
