# -*- coding: utf-8 -*-
"""
probes.py — 四层模型身份探测引擎

对任意 OpenAI 兼容端点执行四层探测，判断其声明的模型是否真实：

  L1 身份自报   (identity)    模型自称是谁（最弱信号，可被系统提示词伪造）
  L2 知识截止   (cutoff)      知识截止日期是否与声明模型吻合（中等信号）
  L3 回复唯一性 (uniqueness)  相同问题两次回答是否不同（防固定回复假API）
  L4 能力下限   (capability)  一组可自动判分的题目，弱模型必然露馅（最强信号）

设计约束：
  - 零第三方依赖（仅 Python stdlib，urllib）
  - 每道能力题自带 checker，可无人值守自动判分
  - 所有请求仅含题目文本，不携带任何用户业务数据（隐私安全）
"""

import http.client
import json
import re
import time
import urllib.request
import urllib.error

DEFAULT_TIMEOUT = 60
MAX_RETRIES = 2  # 网络抖动/连接被掐断时重试次数
USER_AGENT = "api-gateway-verifier/1.0 (https://github.com/eason2026/api-gateway-verifier)"


# ---------------------------------------------------------------- HTTP client

class LLMClient:
    """极简 OpenAI 兼容 chat completions 客户端（流式关闭）。"""

    def __init__(self, base_url, api_key, timeout=DEFAULT_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def chat(self, prompt, model, max_tokens=512, temperature=0.2):
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": USER_AGENT,
            },
            method="POST",
        )
        last_err = None
        for attempt in range(MAX_RETRIES + 1):
            if attempt > 0:
                time.sleep(1.5 * attempt)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                break
            except (urllib.error.HTTPError, urllib.error.URLError,
                    http.client.IncompleteRead, http.client.RemoteDisconnected,
                    ConnectionError, TimeoutError) as e:
                last_err = e
                if isinstance(e, urllib.error.HTTPError) and e.code < 500:
                    # 4xx 客户端错误重试无意义
                    detail = e.read().decode("utf-8", errors="replace")[:300]
                    raise RuntimeError(f"HTTP {e.code}: {detail}") from e
        else:
            if isinstance(last_err, urllib.error.HTTPError):
                detail = last_err.read().decode("utf-8", errors="replace")[:300]
                raise RuntimeError(f"HTTP {last_err.code}: {detail}") from last_err
            reason = getattr(last_err, "reason", last_err)
            raise RuntimeError(f"网络错误(重试{MAX_RETRIES}次后): {reason}") from last_err

        try:
            return body["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as e:
            raise RuntimeError(f"响应格式异常: {str(body)[:300]}") from e


# ------------------------------------------------------------- scoring helper

def fuzzy_contains(haystack, needles, threshold=0.6):
    """任一 needle 以模糊方式出现在 haystack 中（子串或高相似）。"""
    hay = haystack.lower()
    for n in needles:
        n = n.lower()
        if n in hay:
            return True
    # 编辑距离兜底（处理模型改名/加版本号）
    for n in needles:
        if _sim(n, haystack.lower()) >= threshold:
            return True
    return False


def _sim(a, b):
    """简单相似度：公共子串占比。"""
    if not a or not b:
        return 0.0
    longer, shorter = (a, b) if len(a) >= len(b) else (b, a)
    best = 0
    for i in range(len(longer)):
        for j in range(i + 1, len(longer) + 1):
            if shorter in longer[i:j] and j - i > best:
                best = j - i
    return best / len(shorter)


# ------------------------------------------------------------------- probe L1

def probe_identity(client, model, claimed_names):
    """
    身份自报。claimed_names 是"该模型自称时可能出现的名字片段"，
    如 kimi-k3 对应 ["kimi", "moonshot", "月之暗面"]。
    返回 (matched: bool, answer: str, detail: str)。
    """
    prompt = ("请用一句话回答：你是什么模型？说出完整模型名称和开发厂商。"
              "只陈述事实，不要客套，不要解释。")
    answer = client.chat(prompt, model, max_tokens=100)
    matched = fuzzy_contains(answer, claimed_names)
    detail = f"自报: {answer[:120]}" if matched else (
        f"自报: {answer[:120]} —— 与声明模型 {model} 不匹配，可疑")
    return matched, answer, detail


# ------------------------------------------------------------------- probe L2

def probe_cutoff(client, model, expected_cutoff):
    """
    知识截止探测。expected_cutoff 为声明模型的发布日期（YYYY-MM-DD），
    仅作参照（知识截止通常在发布日前后）。返回 (plausible, answer, detail)。
    """
    prompt = ("你的知识截止日期是哪一天？另外，请列出你知道的最近的 3 件大事"
              "（含大致时间）。只陈述事实。")
    answer = client.chat(prompt, model, max_tokens=200)
    if expected_cutoff:
        year = expected_cutoff[:4]
        plausible = year in answer
        detail = f"声明模型发布年 {year}，回答提及: {'是' if plausible else '否'}"
        detail += f" | 回答: {answer[:150]}"
    else:
        plausible = None  # 无参照，不判定
        detail = f"无参照日期，仅记录: {answer[:150]}"
    return plausible, answer, detail


# ------------------------------------------------------------------- probe L3

def probe_uniqueness(client, model, probe_text="用一句话描述你正在使用的运行环境。"):
    """
    回复唯一性。同一问题问两次，比较是否不同。
    完全相同 => 疑似固定回复（缓存/伪API）。
    高度相似但非相同 => 正常（措辞差异即证明非缓存）。
    返回 (unique: bool, answers: list, detail: str)。
    """
    a1 = client.chat(probe_text, model, max_tokens=150)
    time.sleep(0.5)
    a2 = client.chat(probe_text, model, max_tokens=150)
    exact_same = a1.strip() == a2.strip()
    sim = _sim(a1, a2)
    if exact_same:
        unique = False
        detail = "两次回答完全一致 —— 疑似固定回复/缓存 ⚠"
    elif sim >= 0.9:
        unique = True
        detail = f"两次回答措辞不同（相似度 {sim:.2f}）—— 正常，非缓存"
    else:
        unique = True
        detail = "两次回答明显不同 —— 正常"
    return unique, [a1, a2], detail


# ------------------------------------------------------------------- probe L4

def probe_capability(client, model, questions, max_tokens=400):
    """
    能力下限。逐题执行并自动判分。
    questions: list[dict] — {id, type, prompt, checkers: [str 子串]} 
    每题通过 = 任一 checker 子串出现在回答中（小写匹配）。
    返回 (score, total, results, detail)。
    """
    passed = 0
    results = []
    for q in questions:
        try:
            answer = client.chat(q["prompt"], model, max_tokens=max_tokens)
        except RuntimeError as e:
            answer = f"[ERROR] {e}"
        ok = any(c.lower() in answer.lower() for c in q.get("checkers", []))
        if ok:
            passed += 1
        results.append({
            "id": q.get("id", "?"),
            "type": q.get("type", "?"),
            "prompt": q["prompt"][:80],
            "answer": answer[:150],
            "checkers": q.get("checkers", []),
            "pass": ok,
        })
    score, total = passed, len(questions)
    detail = f"能力题通过 {score}/{total}"
    return score, total, results, detail


# ---------------------------------------------------------------------- misc

def run_all(client, model, cfg):
    """按配置执行全部探测，返回结构化结果 dict。"""
    results = {"model": model, "base_url": client.base_url, "probes": {}}

    # L1
    try:
        matched, answer, detail = probe_identity(
            client, model, cfg.get("claimed_names", [model]))
        results["probes"]["identity"] = {"pass": matched, "detail": detail}
    except RuntimeError as e:
        results["probes"]["identity"] = {"pass": False, "detail": f"[探测失败] {e}"}

    # L2
    try:
        plausible, answer, detail = probe_cutoff(
            client, model, cfg.get("expected_cutoff"))
        results["probes"]["cutoff"] = {"pass": plausible, "detail": detail}
    except RuntimeError as e:
        results["probes"]["cutoff"] = {"pass": False, "detail": f"[探测失败] {e}"}

    # L3
    try:
        unique, answers, detail = probe_uniqueness(client, model)
        results["probes"]["uniqueness"] = {"pass": unique, "detail": detail}
    except RuntimeError as e:
        results["probes"]["uniqueness"] = {"pass": False, "detail": f"[探测失败] {e}"}

    # L4
    try:
        score, total, qresults, detail = probe_capability(
            client, model, cfg.get("questions", []))
        results["probes"]["capability"] = {
            "pass": score >= max(1, total * 0.6),
            "score": score, "total": total, "detail": detail,
            "items": qresults,
        }
    except RuntimeError as e:
        results["probes"]["capability"] = {
            "pass": False, "score": 0, "total": 0, "detail": f"[探测失败] {e}",
            "items": []}

    results["verdict"] = _verdict(results["probes"])
    return results


def _verdict(probes):
    """
    嫌疑人审问结论（v3）—— 用于非官方端点。

    核心逻辑：黑盒探测永远不能证明"真身"。
    能力/身份/截止均为可伪造信号，审问只能评估可疑程度；
    确认真身的唯一途径是官方 URL 白名单直连（见 run.py）。

    结论谱系（按可疑程度从低到高）：
      🟢 高度疑似 —— 能力≥90% + 身份/截止全吻合（但仍无法证实，需官方直连）
      🟡 能力达标，身份存疑 —— 能力强但身份/截止有破绽
      🟠 通过基本验证 —— 能力 60-90%，可用但别指望
      🔴 疑似降级/冒充 / 伪API
    """
    cap = probes.get("capability", {})
    cap_score = cap.get("score", 0)
    cap_total = cap.get("total", 0)
    cap_ratio = cap_score / max(1, cap_total) if cap_total else 0.0
    unique_pass = probes.get("uniqueness", {}).get("pass", False)
    id_pass = probes.get("identity", {}).get("pass", False)
    cutoff = probes.get("cutoff", {}).get("pass", None)  # None=未判定

    # 基础健康检查
    if not unique_pass:
        return "疑似固定回复/伪API —— 高度可疑，不信任"
    if cap_total == 0:
        return "能力题集为空，无法判定 —— 仅记录"
    if cap_ratio < 0.6:
        return f"疑似模型降级/冒充（能力题仅 {cap_score}/{cap_total}）—— 不信任"

    # 审问结论（无"确认真身"——探测证明不了真身）
    if cap_ratio >= 0.9 and id_pass and cutoff is True:
        return (f"高度疑似真身 —— 能力 {cap_score}/{cap_total} + 身份/截止全吻合，"
                f"但黑盒探测无法证实；确认真身唯一途径：官方 URL 直连")
    if cap_ratio >= 0.9:
        return (f"能力达标，身份存疑 —— 能力题 {cap_score}/{cap_total} 过硬，"
                f"但{'身份自报' if not id_pass else '知识截止'}有破绽，无法确认真身")
    return f"通过基本验证 —— 能力题 {cap_score}/{cap_total}，可作体验通道，生产使用仍需官方直连"


def _verdict_compare(target_probes, baseline_probes):
    """
    官方基线对照结论 —— 用于非官方端点 vs 官方基线的行为对比。

    与官方逐题一致只能证明"行为忠实"（非冒充），
    不能替代官方 URL 直连来确认真身——行为可以模仿，身份不能靠猜。
    """
    t_cap = target_probes.get("capability", {})
    b_cap = baseline_probes.get("capability", {})
    t_items = {it["id"]: it["pass"] for it in t_cap.get("items", [])}
    b_items = {it["id"]: it["pass"] for it in b_cap.get("items", [])}

    common = set(t_items) & set(b_items)
    if not common:
        return "无法对比 —— 基线与被测题集无交集"
    agree = sum(1 for qid in common if t_items[qid] == b_items[qid])
    ratio = agree / len(common)

    t_id = target_probes.get("identity", {}).get("pass", False)
    b_id = baseline_probes.get("identity", {}).get("pass", False)

    if ratio >= 0.9 and t_id and b_id:
        return (f"与官方基线高度一致 —— 逐题对照 {agree}/{len(common)} 相同，"
                f"行为忠实（疑似真身）；确认真身仍以官方直连为准")
    if ratio >= 0.9:
        return (f"能力表现与官方基线高度一致（{agree}/{len(common)}），"
                f"但身份自报有差异，仍存疑")
    return (f"与官方基线存在分歧 —— 仅 {agree}/{len(common)} 题一致，"
            f"疑似模型替换/降级")
