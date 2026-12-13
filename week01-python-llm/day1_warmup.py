"""
Week 1 Day 1 热身练习：C 语言转 Python 核心语法映射（约 45 分钟）

练习目标（请尽量不看答案自己完成下面 3 个 TODO）：
1. 动态容器：定义一个 list（类似 C 变长数组），里面放 5 个 dict（类似 C 哈希表/轻量结构体），
   每个字典包含 "name"（姓名）和 "score"（分数）。
2. 列表推导式：一行代码筛选出 score > 80 的学生姓名列表。
3. 异常处理：写一个安全计算平均分的函数，用 try ... except ZeroDivisionError 替代 C 语言错误码。

运行方式：
    python week01-python-llm/day1_warmup.py
"""


def get_high_score_names(students: list[dict]) -> list[str]:
    """筛选分数大于 80 的学生姓名。"""
    # TODO 1：用【列表推导式】返回分数 > 80 的学生姓名列表
    # 提示：写法类似 [item["name"] for item in students if ...]
    return []


def calc_average_score(students: list[dict]) -> float:
    """计算学生平均分；如果列表为空，通过捕获 ZeroDivisionError 返回 0.0。"""
    # TODO 2：理解 try ... except ZeroDivisionError 替代 C 语言错误码（如 if (n == 0) return -1;）
    try:
        total = sum(s["score"] for s in students)
        return total / len(students)
    except ZeroDivisionError:
        return 0.0


def main() -> None:
    # TODO 3：把下面的列表补充完整，至少包含 5 个学生字典（包含 >80 分和 <=80 分的）
    students: list[dict] = [
        {"name": "张三", "score": 88},
        {"name": "李四", "score": 72},
        # 请继续补齐第 3、4、5 位学生...
    ]

    top_students = get_high_score_names(students)
    avg_score = calc_average_score(students)

    print(f"所有学生人数：{len(students)}")
    print(f"80 分以上学生：{top_students}")
    print(f"平均分：{avg_score:.2f}")
    print(f"空列表安全均值测试：{calc_average_score([])}")

    # 自动自检（全部完成并取消下面 3 行注释后，跑通不报错即过关！）
    # assert len(students) >= 5, "请至少定义 5 个学生字典"
    # assert len(top_students) > 0, "请实现 get_high_score_names 列表推导式"
    # print("恭喜！Day 1 热身练习全部自检通过！")


if __name__ == "__main__":
    main()
