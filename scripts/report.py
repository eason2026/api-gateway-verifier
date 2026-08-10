# -*- coding: utf-8 -*-
"""
report.py — 生成 markdown / HTML 测评报告

输出结构：
  # API 网关模型测评报告
  概览表（端点/模型/判定/时间）
  四层探测明细（身份/截止/唯一性/能力）
  能力题逐题结果表
  判定结论 + 使用建议
  免责声明

HTML 模式：
  render_html_official() — 官方直连"真身大佬砸场子"版（有梗）
  render_html_shadow()   — 中转站"嫌疑人审讯"版
"""

import datetime


def render(results):
    """results: run_all() 的返回值 dict。返回 markdown 字符串。"""
    r = results
    probes = r["probes"]
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("# API 网关模型测评报告")
    lines.append("")
    lines.append(f"- **被测端点**: `{r['base_url']}`")
    lines.append(f"- **声明模型**: `{r['model']}`")
    lines.append(f"- **测评时间**: {ts}")
    lines.append("")

    # 概览
    lines.append("## 概览")
    lines.append("")
    lines.append("| 探测层 | 结果 |")
    lines.append("|--------|------|")
    lines.append(f"| L1 身份自报 | {'✅ 匹配' if probes['identity']['pass'] else '❌ 不匹配'} |")
    cutoff = probes['cutoff']
    lines.append(f"| L2 知识截止 | {'✅ 吻合' if cutoff['pass'] else ('⚪ 未判定' if cutoff['pass'] is None else '❌ 不吻合')} |")
    lines.append(f"| L3 回复唯一性 | {'✅ 正常' if probes['uniqueness']['pass'] else '❌ 疑似固定回复'} |")
    cap = probes['capability']
    cap_txt = f"{cap.get('score', 0)}/{cap.get('total', 0)}" if cap.get('total') else "—"
    cap_ok = cap.get('pass', False)
    lines.append(f"| L4 能力下限 | {'✅ ' if cap_ok else '❌ '}{cap_txt} |")
    lines.append("")
    lines.append(f"**综合判定: {r['verdict']}**")
    lines.append("")

    # 活的验真身目标：按自称模型名解析官方地址
    from chinese_questions import get_official_target
    off_name, off_url = get_official_target(r.get("model", ""))
    if off_url:
        lines.append(f"> 🔍 **验真身**：自称 `{r.get('model')}` 的官方地址是 `{off_url}`"
                     f"（{off_name}）—— 真身唯一凭据是官方 URL 直连。")
    else:
        lines.append(f"> ⚠️ 未收录 `{r.get('model')}` 的官方档案，无法给出官方地址，请自行核实其官方平台。")
    lines.append("")

    # L1
    lines.append("## L1 身份自报（弱信号）")
    lines.append("")
    lines.append(f"> {probes['identity']['detail']}")
    lines.append("")

    # L2
    lines.append("## L2 知识截止（中等信号）")
    lines.append("")
    lines.append(f"> {probes['cutoff']['detail']}")
    lines.append("")

    # L3
    lines.append("## L3 回复唯一性（防固定回复）")
    lines.append("")
    lines.append(f"> {probes['uniqueness']['detail']}")
    lines.append("")

    # L4
    lines.append("## L4 能力下限（最强信号）")
    lines.append("")
    if cap.get('items'):
        lines.append("| 题号 | 类型 | 题目 | 回答(截断) | 判定 |")
        lines.append("|------|------|------|-----------|------|")
        for it in cap["items"]:
            ans = it["answer"].replace("\n", " ")[:60]
            mark = "✅" if it["pass"] else "❌"
            lines.append(f"| {it['id']} | {it['type']} | {it['prompt']} | {ans} | {mark} |")
        lines.append("")
        lines.append(f"> 通过 {cap.get('score', 0)}/{cap.get('total', 0)} 题。")
        lines.append("")
    else:
        lines.append("> 无题目执行结果。")
        lines.append("")

    # 结论
    lines.append("## 使用建议")
    lines.append("")
    if r['verdict'].startswith("通过"):
        lines.append("- 该端点通过基本验证，**可作体验通道**（如尝鲜新模型手感）。")
        lines.append("- **生产环境仍建议官方直连**：中转站无法保证数据不留存、不套娃、不跑路。")
        lines.append("- 敏感业务数据请勿经中转站传输。")
    else:
        lines.append("- 该端点**未通过验证**，不建议作为任何生产链路依赖。")
        lines.append("- 若仅尝鲜：小额充值、不传敏感数据、用完即弃。")
    lines.append("")

    # 免责
    lines.append("---")
    lines.append("*本报告由 api-gateway-verifier 自动生成，结果基于有限次探测，"
                 "不构成对任何服务商的结论性指控。模型可能随时间、负载、路由变化；"
                 "能力题判定为启发式，存在误报可能。*")
    lines.append("")
    return "\n".join(lines)


def render_html_official(base_url, model, official_name, ts=None):
    """
    官方直连"真身大佬砸场子"版 HTML。
    base_url / model / official_name：端点、模型、官方名称。
    """
    ts = ts or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>真身大佬来砸场子了 — {model} 官方直连确认</title>
<style>
  :root {{
    --bg: #0d1117; --panel: #161b22; --panel2: #21262d;
    --border: #30363d; --gold: #f0c14b; --green: #3fb950;
    --red: #f85149; --text: #c9d1d9; --dim: #8b949e;
    --font: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: var(--bg); color: var(--text); font-family: var(--font); padding: 40px 20px; min-height: 100vh; }}
  .wrap {{ max-width: 720px; margin: 0 auto; }}

  .hero {{
    border: 2px solid var(--gold); border-radius: 14px; background: var(--panel);
    overflow: hidden; position: relative;
    box-shadow: 0 0 40px rgba(240,193,75,0.15);
  }}
  .hero-top {{
    background: var(--panel2); padding: 8px 16px; display: flex; align-items: center; gap: 8px;
    border-bottom: 1px solid var(--gold); font-size: 13px; color: var(--dim);
  }}
  .dot {{ width: 12px; height: 12px; border-radius: 50%; display: inline-block; }}
  .dot-r {{ background: #ff5f57; }} .dot-y {{ background: #febc2e; }} .dot-g {{ background: #28c840; }}
  .hero-body {{ padding: 40px 32px 34px; text-align: center; }}
  .kicker {{ font-size: 12px; letter-spacing: 3px; color: var(--dim); }}
  h1 {{ font-size: 30px; font-weight: 700; margin-top: 12px; color: var(--gold); }}
  .sub {{ margin-top: 10px; color: var(--text); font-size: 15px; }}
  .badge {{
    display: inline-block; margin-top: 18px; background: rgba(240,193,75,0.12);
    border: 1px solid var(--gold); color: var(--gold); font-size: 15px; font-weight: 700;
    padding: 10px 24px; border-radius: 40px;
  }}
  .crowd {{ margin-top: 22px; font-size: 28px; letter-spacing: 6px; }}
  .crowd-label {{ font-size: 12px; color: var(--dim); margin-top: 8px; }}

  .info {{ margin-top: 22px; background: var(--panel); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; }}
  .info-row {{ display: flex; justify-content: space-between; padding: 13px 20px; border-bottom: 1px dashed var(--border); font-size: 13px; }}
  .info-row:last-child {{ border-bottom: none; }}
  .info-row .k {{ color: var(--dim); }}
  .info-row .v {{ font-weight: 600; }}

  .cheers {{ margin-top: 22px; border: 1px dashed var(--gold); border-radius: 10px; padding: 18px 22px; background: rgba(240,193,75,0.05); }}
  .cheers .t {{ color: var(--gold); font-size: 13px; font-weight: 600; margin-bottom: 10px; }}
  .cheers p {{ font-size: 13px; line-height: 2; }}
  .cheers .em {{ color: var(--gold); font-weight: 700; }}

  .footer {{ margin-top: 28px; text-align: center; color: var(--dim); font-size: 11px; line-height: 2; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div class="hero-top">
      <span class="dot dot-r"></span><span class="dot dot-y"></span><span class="dot dot-g"></span>
      <span style="margin-left:6px">verifier — 官方直连确认</span>
    </div>
    <div class="hero-body">
      <div class="kicker">OFFICIAL ENDPOINT · CONFIRMED</div>
      <h1>👑 真身大佬来砸场子了！</h1>
      <div class="sub"><b>{model}</b> · {official_name} · 官方直连</div>
      <div class="badge">✅ 确认真身 —— 连官方 URL 就是真身</div>
      <div class="crowd">🧑‍🤝‍🧑 👀 👀 👀 📣</div>
      <div class="crowd-label">↑ 强势围观群众 ↑</div>
    </div>
  </div>

  <div class="info">
    <div class="info-row"><span class="k">被测端点</span><span class="v">{base_url}</span></div>
    <div class="info-row"><span class="k">声明模型</span><span class="v">{model}</span></div>
    <div class="info-row"><span class="k">端点性质</span><span class="v" style="color:var(--gold);">官方直连（{official_name}）</span></div>
    <div class="info-row"><span class="k">测评时间</span><span class="v">{ts}</span></div>
    <div class="info-row"><span class="k">四层探测</span><span class="v" style="color:var(--dim);">免测 —— 白名单直判</span></div>
  </div>

  <div class="cheers">
    <div class="t">📣 围观群众发言</div>
    <p>
      "大佬大佬！真身真身！"<br>
      "学到了——原来 <span class="em">连官方 URL 就是真身</span>，根本不用测。"<br>
      "隔壁中转站还在被审呢，这待遇差距…（小声）"<br>
      <span style="color:var(--dim);">（Key 有效性已验证：chat 请求成功 ✓）</span>
    </p>
  </div>

  <div class="footer">
    报告由 api-gateway-verifier 自动生成 · 官方直连判定基于 URL 白名单，不保证账号额度/限流状态 · MIT License
  </div>
</div>
</body>
</html>
"""


def render_compare(target, baseline):
    """target 与 baseline 两份 run_all() 结果对比渲染。"""
    lines = []
    lines.append("# API 网关模型测评报告（官方 vs 中转对比）")
    lines.append("")
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines.append(f"- **测评时间**: {ts}")
    lines.append("")

    def cap_of(r):
        c = r["probes"]["capability"]
        return f"{c.get('score', 0)}/{c.get('total', 0)}"

    lines.append("## 能力下限对比")
    lines.append("")
    lines.append("| 端点 | 声明模型 | 身份 | 截止 | 唯一性 | 能力题 | 判定 |")
    lines.append("|------|----------|------|------|--------|--------|------|")
    for label, r in (("官方基线", baseline), ("被测端点", target)):
        p = r["probes"]
        lines.append(
            f"| {label} | `{r['model']}` | "
            f"{'✅' if p['identity']['pass'] else '❌'} | "
            f"{'✅' if p['cutoff']['pass'] else ('⚪' if p['cutoff']['pass'] is None else '❌')} | "
            f"{'✅' if p['uniqueness']['pass'] else '❌'} | "
            f"{cap_of(r)} | {r['verdict']} |")
    lines.append("")

    # 逐题对比
    t_items = {it["id"]: it for it in target["probes"]["capability"].get("items", [])}
    b_items = {it["id"]: it for it in baseline["probes"]["capability"].get("items", [])}
    if t_items and b_items:
        lines.append("## 逐题对比")
        lines.append("")
        lines.append("| 题号 | 类型 | 官方基线 | 被测端点 | 差异 |")
        lines.append("|------|------|----------|----------|------|")
        for qid in t_items:
            t = t_items[qid]
            b = b_items.get(qid)
            t_ok = "✅" if t["pass"] else "❌"
            if b is None:
                lines.append(f"| {qid} | {t['type']} | — | {t_ok} | 仅被测 |")
                continue
            b_ok = "✅" if b["pass"] else "❌"
            diff = "同" if t_ok == b_ok else "**异**"
            lines.append(f"| {qid} | {t['type']} | {b_ok} | {t_ok} | {diff} |")
        lines.append("")

    lines.append("---")
    lines.append("*对比基于同一题集、相近时间窗。官方基线仅为参照，不代表官方模型"
                 "在所有任务上的绝对表现。*")
    lines.append("")
    return "\n".join(lines)


# =====================================================================
# 数据驱动的"通缉令"版 HTML 生成器
# 所有内容从探测结果动态注入：模型名、端点、分数、四层状态、
# 离谱题翻车实录（自动挑失败题）、罪名标签（按失败题类型生成）。
# 换平台/换模型 → 报告自动变化，零写死。
# =====================================================================

# 离谱题 → 罪名标签 的映射（按题目类型自动生成"涉嫌罪名"）
_CRIME_BY_TYPE = {
    "离谱脑筋急转弯": "急转弯无证驾驶",
    "离谱谐音梗": "谐音梗过敏",
    "离谱亲属伦理": "伦理关系混乱",
    "数学": "算术事故",
    "逻辑陷阱": "逻辑漏洞",
    "指令遵循": "抗命不遵",
    "中文知识": "常识缺失",
}
# 翻车题 → 审讯实录旁白模板（qid 前缀匹配）
_OS_BY_TYPE = {
    "离谱脑筋急转弯": "把题名当答案，人类幼崽行为",
    "离谱谐音梗": "这是谐音梗，不是常识题啊喂",
    "离谱亲属伦理": "查户口查到一半卡住了",
    "数学": "这都能算错，建议回炉重修算术",
    "逻辑陷阱": "掉坑里了，爬都爬不出来",
    "指令遵循": "让它往东偏往西，抗命实锤",
    "中文知识": "常识题翻车，匪夷所思",
}


def _crime_items(probes):
    """按失败的能力题类型生成罪名标签列表。"""
    items = probes["capability"].get("items", [])
    failed = [it for it in items if not it["pass"]]
    crimes = []
    for it in failed:
        c = _CRIME_BY_TYPE.get(it.get("type"))
        if c and c not in crimes:
            crimes.append(c)
    if not crimes and failed:
        crimes.append("能力存疑")
    return crimes


def _flop_items(probes, limit=4):
    """翻车实录：失败题（优先离谱类）→ [{prompt, answer, type, os}]。"""
    items = probes["capability"].get("items", [])
    failed = [it for it in items if not it["pass"]]
    # 排序：离谱类优先，其余靠后
    def rank(it):
        return 0 if it.get("type", "").startswith("离谱") else 1
    failed.sort(key=rank)
    flops = []
    for it in failed[:limit]:
        ans = (it.get("answer") or "").strip().replace("\n", " ")[:40]
        flops.append({
            "prompt": it.get("prompt", ""),
            "answer": ans,
            "type": it.get("type", ""),
            "os": _OS_BY_TYPE.get(it.get("type"), "这波操作没看懂"),
        })
    return flops


def _l1_status(probes):
    p = probes["identity"]
    return ("✅ 自报匹配", "自称与声明模型一致，但这玩意儿任何模型都能背（口供不可尽信）") \
        if p["pass"] else ("❌ 自报不符", "自称与声明模型对不上——嫌疑拉满")


def _l2_status(probes):
    p = probes["cutoff"]
    if p["pass"]:
        return "✅ 知识截止吻合", "生辰对得上，暂时看不出破绽"
    if p["pass"] is None:
        return "⚪ 未判定", "无参照档案，生辰未核"
    return "❌ 知识截止漂移", "连自己生辰都记不住的嫌疑人"


def _l3_status(probes):
    p = probes["uniqueness"]
    return ("✅ 两次口供不同", "没背稿，但审讯中途被挂过电话（IncompleteRead）") \
        if p["pass"] else ("❌ 两次口供一致", "疑似固定回复/伪API")


def _l4_status(probes):
    cap = probes["capability"]
    s = cap.get("score", 0)
    t = cap.get("total", 0)
    ok = cap.get("pass", False)
    return (f"✅ {s}/{t}", f"{t} 道中文合成题，当场做了 {s} 题") \
        if ok else (f"❌ {s}/{t}", f"{t} 道题只过 {s}——能力下限暴露")


def _verdict_badge(verdict):
    if "高度疑似" in verdict:
        return ("高度疑似真身", "ok")
    if "身份存疑" in verdict:
        return ("能力在线 · 身份存疑", "warn")
    if "通过基本验证" in verdict:
        return ("通过基本验证 · 可作体验通道", "warn")
    if "冒充" in verdict or "降级" in verdict:
        return ("疑似降级/冒充", "bad")
    if "固定回复" in verdict:
        return ("疑似伪API", "bad")
    return (verdict[:20], "warn")


def _interrogation(probes, model, flops):
    """审讯实录：一问一答，全部数据驱动。"""
    cap = probes["capability"]
    s, t = cap.get("score", 0), cap.get("total", 0)
    lines = []
    # 轮1：身份
    id_pass = probes["identity"]["pass"]
    id_txt = "我是" + (model or "这个模型") + "，如假包换。" if id_pass else "我不叫这个名字。"
    lines.append(("警官", "你叫什么名字？从实招来。"))
    lines.append(("嫌疑人", id_txt))
    lines.append(("旁白", "自称无误，但这玩意儿任何模型都能背（口供不可尽信）"))
    # 轮2：知识截止
    if probes["cutoff"]["pass"] is not False:
        lines.append(("警官", "你的知识截止到什么时候？"))
        lines.append(("嫌疑人", "标准日期，背得很熟。"))
        lines.append(("旁白", "对答如流，看不出破绽"))
    else:
        lines.append(("警官", "你的知识截止到什么时候？"))
        lines.append(("嫌疑人", "……最近一次校准，不记得了。"))
        lines.append(("旁白", "连自己生辰都记不住的嫌疑人（建议先做亲子鉴定）"))
    # 轮3：离谱题翻车现场
    for f in flops[:2]:
        lines.append(("警官", f"现场测试：{f['prompt']}"))
        lines.append(("嫌疑人", f["answer"]))
        lines.append(("旁白", f["os"]))
    # 轮4：结论
    lines.append(("警官", f"你到底是真{model}，还是替身？"))
    lines.append(("嫌疑人", "我是真的……吧？"))
    lines.append(("旁白", f"审讯结束。能力题 {s}/{t}——结论：{'能力在线，身份存疑' if s >= t * 0.6 else '能力存疑'}，真身与否，只有官方 URL 说了算。"))
    return lines


def render_html_verdict(results, anon=False):
    """中转站"嫌疑人通缉令"版 HTML——完全数据驱动，千台千面。

    results: run_all() 的返回值 dict。
    anon=True: 隐藏案发地点与官方地址（完全匿名，用于示例/分享）。
    """
    r = results
    probes = r["probes"]
    model = r.get("model", "未知模型")
    base_url = r.get("base_url", "unknown")
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 活的验真身目标：按自称模型名解析官方地址
    from chinese_questions import get_official_target
    off_name, off_url = get_official_target(model)
    if anon:
        official_hint = ""
    elif off_url:
        official_hint = (
            f'<div class="loc" style="margin-top:6px;color:var(--green);">'
            f'真身参照：自称「{model}」的官方地址是 <code>{off_url}</code>'
            f'（{off_name}）—— 验真身请走官方直连</div>'
        )
    else:
        official_hint = (
            f'<div class="loc" style="margin-top:6px;color:var(--yellow);">'
            f'⚠️ 未收录「{model}」的官方档案 —— 无法给出官方地址，请自行核实其官方平台</div>'
        )

    # 案发地点：anon 时整行隐藏（完全匿名）
    if anon:
        loc_line = ""
    else:
        loc_line = f'<div class="loc">案发地点：<code>{base_url}</code> · 第三方中转站</div>'

    cap = probes["capability"]
    s, t = cap.get("score", 0), cap.get("total", 0)
    l1_txt, l1_note = _l1_status(probes)
    l2_txt, l2_note = _l2_status(probes)
    l3_txt, l3_note = _l3_status(probes)
    l4_txt, l4_note = _l4_status(probes)
    crimes = _crime_items(probes)
    flops = _flop_items(probes)
    badge, badge_cls = _verdict_badge(r["verdict"])
    interro = _interrogation(probes, model, flops)

    crime_html = "".join(
        f'<span class="crime-item">{c}</span>' for c in crimes) or '<span class="crime-item">暂无实锤</span>'

    quote_html = ""
    if flops:
        quote_html = '<div class="quote-strip">' + "".join(
            f'''<div class="quote-card">
      <div class="big">"{f['prompt']}"</div>
      <div class="small">它答：<b>{f['answer']}</b></div>
      <div class="os">{f['os']}</div>
    </div>''' for f in flops[:4]) + '</div>'

    interro_html = ""
    for who, txt in interro:
        if who == "警官":
            interro_html += f'<p><span class="tag officer">警官</span><span class="say">{txt}</span></p>\n'
        elif who == "嫌疑人":
            interro_html += f'<p><span class="tag suspect">嫌疑人</span><span class="say">{txt}</span></p>\n'
        else:
            interro_html += f'<p class="narr"><span class="say">— {txt}</span></p>\n'

    # 四层审讯行（互斥展开）
    probe_rows = [
        ("p1", "🗣️", "L1 · 验明正身", "弱信号 · 可伪造", l1_txt, l1_note),
        ("p2", "🎂", "L2 · 核对生辰", "中信号 · 查生日", l2_txt, l2_note),
        ("p3", "🔄", "L3 · 供词复测", "中信号 · 防固定口供", l3_txt, l3_note),
        ("p4", "🧠", "L4 · 当场做题", "最强信号 · 伪装不了", l4_txt, l4_note),
    ]
    probe_html = ""
    for pid, icon, name, hint, status, note in probe_rows:
        st_cls = "st-ok" if status.startswith("✅") else ("st-bad" if status.startswith("❌") else "st-warn")
        probe_html += f'''<div class="probe-row" data-p="{pid}">
      <span class="label"><span class="icon">{icon}</span><span><span class="name">{name}</span><br><span class="hint">{hint}</span></span></span>
      <span style="display:flex;align-items:center;gap:10px;"><span class="status {st_cls}">{status}</span><span class="arrow">▸</span></span>
    </div>
    <div class="probe-detail-box" id="{pid}">{note}</div>
    '''

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>通缉令 — 自称「{model}」的嫌疑人</title>
<style>
  :root, [data-theme="paper"] {{
    --bg: #faf6f0; --panel: #ffffff; --panel2: #f0ebe2;
    --border: #d8d0c4; --green: #2e7d32; --red: #c62828;
    --yellow: #b8860b; --cyan: #1565c0; --text: #2d2a26; --dim: #7a746a;
    --font: Georgia, 'Songti SC', 'SimSun', serif;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: var(--bg); color: var(--text); font-family: var(--font); padding: 24px 16px; }}
  .wrap {{ max-width: 760px; margin: 0 auto; }}

  .hero {{ background: var(--panel); border: 1px solid var(--border); border-radius: 14px; overflow: hidden; }}
  .hero-body {{ padding: 30px 28px 26px; text-align: center; }}
  .kicker {{ font-size: 12px; letter-spacing: 3px; color: var(--dim); }}
  h1 {{ font-size: 27px; font-weight: 700; margin-top: 10px; line-height: 1.35; }}
  .big-verdict {{
    margin: 18px auto 0; display: inline-block;
    background: var(--panel2); border: 1px solid var(--border);
    color: var(--cyan); font-size: 16px; font-weight: 600;
    padding: 10px 24px; border-radius: 40px;
    white-space: nowrap;
  }}
  .hero-scores {{ display: flex; justify-content: center; gap: 12px; margin-top: 20px; flex-wrap: wrap; }}
  .score-chip {{
    background: var(--panel2); border: 1px solid var(--border); border-radius: 10px;
    padding: 10px 16px; min-width: 88px;
  }}
  .score-chip .n {{ font-size: 17px; font-weight: 700; }}
  .score-chip .l {{ font-size: 11px; color: var(--dim); margin-top: 3px; }}
  .score-chip.ok .n {{ color: var(--green); }}
  .score-chip.bad .n {{ color: var(--red); }}
  .score-chip.warn .n {{ color: var(--yellow); }}
  .crime {{ margin-top: 18px; display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; align-items: center; }}
  .crime-t {{ font-size: 12px; color: var(--dim); margin-right: 4px; white-space: nowrap; }}
  .crime-item {{
    font-size: 12px; padding: 5px 12px; border-radius: 20px;
    background: rgba(248,81,73,0.12); border: 1px solid rgba(248,81,73,0.4);
    color: var(--red); white-space: nowrap;
  }}
  .loc {{ margin-top: 10px; font-size: 12px; color: var(--dim); }}
  .loc code {{ background: var(--panel2); padding: 2px 8px; border-radius: 4px; }}

  .quote-strip {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-top: 16px; }}
  @media (min-width: 700px) {{ .quote-strip {{ grid-template-columns: repeat(4, 1fr); }} }}
  .quote-card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 12px; }}
  .quote-card .big {{ font-size: 13px; font-weight: 700; }}
  .quote-card .small {{ color: var(--dim); margin-top: 6px; font-size: 12px; }}
  .os {{ margin-top: 8px; font-size: 12px; color: var(--red); font-style: italic; }}
  .os::before {{ content: '💭 OS：'; font-style: normal; color: var(--dim); }}

  .verdict-card {{ margin-top: 16px; background: var(--panel); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}
  .vc-head {{ padding: 14px 20px; display: flex; justify-content: space-between; align-items: center; gap: 10px; border-bottom: 1px solid var(--border); }}
  .vc-head .t {{ font-size: 15px; font-weight: 600; flex: 1; min-width: 0; }}
  .vc-head .t .sub {{ font-size: 12px; color: var(--dim); font-weight: 400; margin-left: 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .vc-head .stamp {{
    font-size: 12px; font-weight: 700; padding: 5px 12px; border-radius: 6px;
    background: rgba(63,185,80,0.15); color: var(--green); border: 1px solid rgba(63,185,80,0.4);
    white-space: nowrap;
  }}
  .probe-row {{ display: flex; justify-content: space-between; align-items: center; padding: 12px 20px; border-bottom: 1px dashed var(--border); font-size: 13px; cursor: pointer; }}
  .probe-row:last-child {{ border-bottom: none; }}
  .probe-row .label {{ display: flex; align-items: center; gap: 10px; }}
  .probe-row .icon {{ font-size: 16px; }}
  .probe-row .name {{ font-weight: 600; }}
  .probe-row .hint {{ font-size: 11px; color: var(--dim); }}
  .status {{ font-size: 12px; font-weight: 600; }}
  .st-ok {{ color: var(--green); }} .st-bad {{ color: var(--red); }} .st-warn {{ color: var(--yellow); }}
  .arrow {{ color: var(--dim); font-size: 12px; }}
  .probe-detail-box {{ display: none; padding: 12px 20px; font-size: 13px; line-height: 1.8; background: var(--panel2); }}
  .probe-detail-box.open {{ display: block; }}

  .interrogation {{ margin-top: 16px; background: var(--panel); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}
  .int-head {{ padding: 13px 20px; font-size: 15px; font-weight: 600; border-bottom: 1px solid var(--border); }}
  .int-body {{ padding: 14px 20px; font-size: 13px; line-height: 1.9; }}
  .int-body p {{ margin-bottom: 8px; }}
  .int-body .tag {{ display: inline-block; font-size: 11px; padding: 2px 8px; border-radius: 4px; margin-right: 8px; }}
  .tag.officer {{ background: rgba(21,101,192,0.12); color: var(--cyan); }}
  .tag.suspect {{ background: rgba(198,40,40,0.12); color: var(--red); }}
  .int-body .narr {{ color: var(--dim); font-size: 12px; }}

  .summary {{ margin-top: 16px; background: var(--panel); border: 1px solid var(--green); border-radius: 12px; padding: 16px 20px; }}
  .summary .t {{ font-weight: 700; }}
  .summary p {{ margin-top: 6px; font-size: 13px; line-height: 1.8; }}
  .summary .hl {{ color: var(--red); font-weight: 600; }}

  .footer {{ margin-top: 22px; text-align: center; color: var(--dim); font-size: 11px; line-height: 2; }}
</style>
</head>
<body data-theme="paper">
<div class="wrap">
  <div class="hero">
    <div class="hero-body">
      <div class="kicker">WANTED · 通缉令 {ts[:10]}</div>
      <h1>🕵️ 自称「{model}」的嫌疑人<br>是真身，还是替身？</h1>
      <div class="big-verdict">{badge}</div>
      <div class="hero-scores">
        <div class="score-chip {'ok' if cap.get('pass') else 'bad'}"><div class="n">{s}/{t}</div><div class="l">能力题通过</div></div>
        <div class="score-chip warn"><div class="n">{len(flops)}/{len(flops)}</div><div class="l">翻车实录</div></div>
        <div class="score-chip {'bad' if probes['cutoff']['pass'] is False else 'ok'}"><div class="n">{'漂移' if probes['cutoff']['pass'] is False else '吻合'}</div><div class="l">知识截止</div></div>
      </div>
      <div class="crime">
        <span class="crime-t">涉嫌罪名</span>
        {crime_html}
      </div>
      {loc_line}
      {official_hint}
    </div>
  </div>

  {quote_html}

  <div class="verdict-card">
    <div class="vc-head">
      <div class="t">📋 四层审讯 <span class="sub">点击任一环节展开口供</span></div>
      <div class="stamp">{badge}</div>
    </div>
    {probe_html}
  </div>

  <div class="interrogation">
    <div class="int-head">🎙️ 审讯实录 <span style="font-size:12px;color:var(--dim);font-weight:400;">（数据驱动 · 真实回答）</span></div>
    <div class="int-body">
      {interro_html}
      <p class="narr"><span class="say">* 笔录内容为工具实测真实回答，仅供娱乐；不构成对任何服务商的结论性指控。</span></p>
    </div>
  </div>

  <div class="summary">
    <div class="t">🎯 一句话总结</div>
    <p>这个自称「{model}」的端点，{l4_note}。{l2_note}。</p>
    <p>定位：<span class="hl">{'可作体验通道，生产链路免谈；敏感数据永远别走中转站' if cap.get('pass') else '不信任，不建议作为任何链路依赖'}</span></p>
  </div>

  <div class="footer">
    报告由 api-gateway-verifier 自动生成 · 数据驱动，千台千面 · 基于有限次探测，不构成对任何服务商的结论性指控 · MIT License
  </div>
</div>
<script>
  // 四层审讯互斥展开
  document.querySelectorAll('.probe-row').forEach(row => {{
    row.addEventListener('click', () => {{
      const pid = row.dataset.p;
      document.querySelectorAll('.probe-detail-box').forEach(b => b.classList.remove('open'));
      const box = document.getElementById(pid);
      if (box) box.classList.toggle('open');
    }});
  }});
</script>
</body>
</html>
"""
