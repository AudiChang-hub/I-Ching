from __future__ import annotations

from datetime import datetime
from pathlib import Path


class SessionExporter:
    def __init__(self, export_dir: Path) -> None:
        self._export_dir = export_dir
        self._export_dir.mkdir(parents=True, exist_ok=True)

    def export_session(self, session: dict, export_format: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        stem = f"session_{session['id']}_{timestamp}"
        if export_format == "txt":
            target = self._export_dir / f"{stem}.txt"
            target.write_text(self._plain_text(session), encoding="utf-8")
            return str(target)
        if export_format == "md":
            target = self._export_dir / f"{stem}.md"
            target.write_text(self._markdown(session), encoding="utf-8")
            return str(target)
        target = self._export_dir / f"{stem}.html"
        target.write_text(self._html(session), encoding="utf-8")
        return str(target)

    def _plain_text(self, session: dict) -> str:
        return (
            f"問題：{session['question']}\n"
            f"卦象：{session['primary_name']} → {session['changed_name']}\n"
            f"摘要：{session['interpretation_summary']}\n\n"
            f"{session['interpretation_full']}\n"
        )

    def _markdown(self, session: dict) -> str:
        return (
            f"# 問卦紀錄 #{session['id']}\n\n"
            f"- 問題：{session['question']}\n"
            f"- 問題類型：{session['question_type']}\n"
            f"- 起卦方式：{session['casting_method']}\n"
            f"- 流派：{session['school_name']}\n"
            f"- 卦象：{session['primary_name']} → {session['changed_name']}\n\n"
            f"## 摘要\n\n{session['interpretation_summary']}\n\n"
            f"## 全文\n\n{session['interpretation_full']}\n"
        )

    def _html(self, session: dict) -> str:
        return f"""<!doctype html>
<html lang="zh-Hant">
<meta charset="utf-8">
<title>問卦紀錄 #{session['id']}</title>
<style>
body {{ font-family: 'Microsoft JhengHei', 'Noto Serif TC', serif; margin: 32px; line-height: 1.8; }}
h1, h2 {{ color: #2b241e; }}
.meta {{ color: #5b5148; }}
pre {{ white-space: pre-wrap; }}
</style>
<h1>問卦紀錄 #{session['id']}</h1>
<p class="meta">問題：{session['question']}<br>流派：{session['school_name']}<br>卦象：{session['primary_name']} → {session['changed_name']}</p>
<h2>摘要</h2>
<p>{session['interpretation_summary']}</p>
<h2>全文</h2>
<pre>{session['interpretation_full']}</pre>
</html>"""

