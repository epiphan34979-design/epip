"""Render opt-in, standalone HTML from the current session's scored attempts."""
import json
import sys
from datetime import datetime
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile


def render(topics):
    blocks = []
    for topic, attempts in topics.items():
        rows = []
        for attempt in attempts:
            passed, total, helped = attempt
            if not (type(passed) is type(total) is int and 0 <= passed <= total
                    and 2 <= total <= 50 and type(helped) is bool):
                raise ValueError("invalid attempt")
            label = "提示后" if helped else "无提示"
            rows.append(f'<p>{label} <meter min="0" max="{total}" value="{passed}"></meter> '
                        f'{passed}/{total}</p>')
        status = "未考察"
        if attempts:
            status = "待复练" if passed < total else ("提示后通过" if helped else "无提示通过")
        blocks.append(f'<section><b>{escape(status)}</b><h2>{escape(topic)}</h2>'
                      + "".join(rows) + "</section>")
    return """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GrillMyRepo · 本轮练习</title>
<style>body{max-width:720px;margin:6vh auto;padding:18px;background:#f1f5f4;color:#173430;
font:16px/1.6 system-ui}section{background:white;border-radius:14px;padding:20px;margin:14px 0}
b{float:right;color:#126354}meter{width:48%;margin:0 4%}h2{font-size:18px;margin:0}
small{letter-spacing:2px;color:#126354}</style><small>GRILLMYREPO / """ + datetime.now().strftime("%Y-%m-%d") + """</small>
<h1>本轮代码练习</h1>按作答顺序展示通过用例数，状态取最后一次。结果仅覆盖本轮样例。
""" + "".join(blocks) + "</html>"


if __name__ == "__main__":
    page = render(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
    folder = (Path.home() / ".grill-my-repo").resolve()
    if folder.is_relative_to(Path(sys.argv[1]).resolve()):
        sys.exit("Choose a narrower project root")
    folder.mkdir(mode=0o700, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder,
                            prefix="report-", suffix=".html", delete=False) as out:
        out.write(page)
        print(out.name)
