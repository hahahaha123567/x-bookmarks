#!/usr/bin/env python3
"""Low-token incremental bookmark workflow CLI."""

from __future__ import annotations

import argparse
import bisect
import datetime as dt
import email.utils
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

INDEX_FILENAME = "X收藏主题整理-2026-11-30.md"
ARTICLE_FILENAME = "X收藏编程与技术深度整合-2026-12-01.md"

CATEGORIES = [
    "编程与技术",
    "AI 创作与内容工具",
    "职业发展与招聘",
    "经济、投资与公共政策",
    "教育、成长与自我管理",
    "生活、文化与关系",
    "外链、图片与主题待核实",
]

TECH_SUBCATEGORIES = [
    "AI 编程与 Agent 工作流",
    "代码评审、测试与交付质量",
    "软件架构与工程治理",
    "编程语言、算法与形式化方法",
    "分布式系统、数据库与可观测性",
    "AI 工程、模型应用与工具生态",
    "开源协作与技术学习",
]

TZ_CN = dt.timezone(dt.timedelta(hours=8))
STATUS_URL_RE = re.compile(r"https://x\.com/([^/]+)/status/(\d+)")
H2_COUNT_RE = re.compile(r"^(## )(.+?)（(\d+) 条）\s*$")
H3_COUNT_RE = re.compile(r"^(### )(.+?)（(\d+) 条）\s*$")
H4_TECH_RE = re.compile(r"^(#### \d+\. )(.+?)（(\d+) 条）\s*$")
TABLE_ROW_RE = re.compile(
    r"^\|\s*(\d+)\s*\|\s*`@?([^`]+)`\s*\|\s*`(\d+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*\[原帖\]\((https://x\.com/[^/]+/status/\d+)\)\s*\|\s*$"
)


def parse_opencli_json(raw: str) -> Any:
    """Extract the first JSON array or object from opencli output (ignoring trailing banners)."""
    idx_arr = raw.find("[")
    idx_obj = raw.find("{")
    candidates = [i for i in (idx_arr, idx_obj) if i != -1]
    if not candidates:
        raise ValueError(f"No JSON found in opencli output: {raw[:200]!r}")
    start = min(candidates)
    decoder = json.JSONDecoder()
    obj, _ = decoder.raw_decode(raw[start:])
    return obj


def to_cn_date(created_at: str | None) -> str | None:
    """Parse X created_at timestamp into YYYY-MM-DD (UTC+8)."""
    if not created_at:
        return None
    try:
        parsed = email.utils.parsedate_to_datetime(created_at)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(TZ_CN).strftime("%Y-%m-%d")
    except Exception:
        return None


def today_cn() -> str:
    return dt.datetime.now(TZ_CN).strftime("%Y-%m-%d")


def paths_for(root: Path) -> dict[str, Path]:
    data_dir = root / "data"
    pending_dir = data_dir / "pending"
    return {
        "root": root,
        "index": root / INDEX_FILENAME,
        "article": root / ARTICLE_FILENAME,
        "data": data_dir,
        "seen": data_dir / "seen_ids.json",
        "outline": data_dir / "outline.json",
        "pending": pending_dir,
        "batch_json": pending_dir / "batch.json",
        "batch_md": pending_dir / "batch.md",
        "decisions": pending_dir / "decisions.json",
    }


def parse_index_file(index_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Parse index markdown into metadata and ordered items."""
    text = index_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    meta: dict[str, Any] = {}
    items: list[dict[str, Any]] = []
    cur_h2: str | None = None
    cur_h3: str | None = None

    for line in lines:
        if line.startswith("- 帖子发布时间范围："):
            m = re.search(r"(\d{4}-\d{2}-\d{2})\s*至\s*(\d{4}-\d{2}-\d{2})", line)
            if m:
                meta["min_date"] = m.group(1)
                meta["max_date"] = m.group(2)
        elif line.startswith("- 最近增量刷新："):
            m = re.search(r"(\d{4}-\d{2}-\d{2})", line)
            if m:
                meta["last_refresh"] = m.group(1)

        m2 = H2_COUNT_RE.match(line)
        if m2:
            cur_h2 = m2.group(2)
            cur_h3 = None
            continue
        m3 = H3_COUNT_RE.match(line)
        if m3:
            cur_h3 = m3.group(2)
            continue

        if line.startswith("- ") and "status/" in line and cur_h2:
            um = STATUS_URL_RE.search(line)
            if not um:
                continue
            author, sid = um.group(1), um.group(2)
            summary = re.sub(r"\s*\[原帖\]\(https://x\.com/[^)]+\)\s*$", "", line[2:]).strip()
            items.append(
                {
                    "id": sid,
                    "author": author,
                    "category": cur_h2,
                    "subcategory": cur_h3,
                    "summary": summary,
                }
            )
    return meta, items


def parse_article_appendix(article_path: Path) -> tuple[dict[str, Any], dict[str, dict[str, str]]]:
    """Parse depth and table_summary from Section 8.2 of the deep article."""
    text = article_path.read_text(encoding="utf-8")
    meta: dict[str, Any] = {}
    m_span = re.search(r"发布时间跨度：(\d{4}-\d{2}-\d{2})\s*至\s*(\d{4}-\d{2}-\d{2})", text)
    if m_span:
        meta["tech_min_date"] = m_span.group(1)
        meta["tech_max_date"] = m_span.group(2)
    m_art = re.search(r"\*\*(\d+)\s*篇\*\*以 X Article", text)
    if m_art:
        meta["article_count"] = int(m_art.group(1))

    rows: dict[str, dict[str, str]] = {}
    in_82 = False
    for line in text.splitlines():
        if line.startswith("### 8.2 "):
            in_82 = True
            continue
        if not in_82:
            continue
        rm = TABLE_ROW_RE.match(line)
        if rm:
            _, author, sid, table_summary, depth, _ = rm.groups()
            rows[sid] = {
                "author": author,
                "table_summary": table_summary,
                "depth": depth,
            }
    return meta, rows


def build_outline(article_path: Path, outline_path: Path) -> dict[str, Any]:
    """Generate compact line-number outline of the deep article."""
    lines = article_path.read_text(encoding="utf-8").splitlines()
    headers: list[tuple[int, int, str]] = []
    for idx, line in enumerate(lines, start=1):
        if line.startswith("## ") or line.startswith("### "):
            level = 2 if line.startswith("## ") else 3
            headers.append((idx, level, line.lstrip("# ").strip()))

    sections = []
    for i, (start, level, title) in enumerate(headers):
        end = headers[i + 1][0] - 1 if i + 1 < len(headers) else len(lines)
        preview = ""
        for ln in lines[start:end]:
            s = ln.strip()
            if s and not s.startswith("#") and s != "---":
                preview = s[:36] + ("…" if len(s) > 36 else "")
                break
        sec_id = title.split("：", 1)[0].split(" ", 1)[0]
        entry: dict[str, Any] = {
            "id": sec_id,
            "title": title,
            "start_line": start,
            "end_line": end,
        }
        if preview:
            entry["preview"] = preview
        if title.startswith("8.2 "):
            entry["managed_by_xflow"] = True
        sections.append(entry)

    sec_lines = ",\n    ".join(json.dumps(s, ensure_ascii=False) for s in sections)
    compact = (
        f'{{\n  "article": {json.dumps(article_path.name, ensure_ascii=False)},\n'
        f'  "total_lines": {len(lines)},\n'
        f'  "sections": [\n    {sec_lines}\n  ]\n}}\n'
    )
    outline_path.parent.mkdir(parents=True, exist_ok=True)
    outline_path.write_text(compact, encoding="utf-8")
    return {"article": article_path.name, "total_lines": len(lines), "sections": sections}


def load_seed_order(seed_path: Path, valid_ids: set[str]) -> list[str]:
    """Load newest-first bookmark ID order from a JSON array or JSONL file."""
    text = seed_path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    raw_items: list[Any]
    if text.startswith("["):
        raw_items = json.loads(text)
    else:
        raw_items = [json.loads(ln) for ln in text.splitlines() if ln.strip()]
    order: list[str] = []
    seen: set[str] = set()
    for it in raw_items:
        sid = str(it["id"] if isinstance(it, dict) else it)
        if sid in valid_ids and sid not in seen:
            order.append(sid)
            seen.add(sid)
    return order


def find_window_anchor_index(
    existing_order: list[str],
    fetched_ids: list[str],
) -> tuple[int, int] | None:
    """Locate the true bottom anchor index in existing_order via longest increasing subsequence."""
    idx_map = {sid: idx for idx, sid in enumerate(existing_order)}
    seq = [idx_map[sid] for sid in fetched_ids if sid in idx_map]
    if not seq:
        return None
    tails: list[int] = []
    for val in seq:
        pos = bisect.bisect_left(tails, val)
        if pos == len(tails):
            tails.append(val)
        else:
            tails[pos] = val
    return tails[-1], len(tails)


def merge_bookmark_order(
    existing_order: list[str],
    window_ids: list[str],
    valid_ids: set[str],
) -> list[str]:
    """Refresh newest-first bookmark_order prefix without dropping any valid remaining items."""
    cleaned_win: list[str] = []
    win_seen: set[str] = set()
    for sid in window_ids:
        if sid in valid_ids and sid not in win_seen:
            cleaned_win.append(sid)
            win_seen.add(sid)

    tail = [sid for sid in existing_order if sid in valid_ids and sid not in win_seen]
    return cleaned_win + tail


def detect_window_removals(
    existing_order: list[str],
    fetched_ids: list[str],
    seen_items: dict[str, Any],
) -> list[str]:
    """Detect items unbookmarked within the fetched window (strictly before LIS anchor)."""
    if not existing_order or not fetched_ids:
        return []
    anchor = find_window_anchor_index(existing_order, fetched_ids)
    if anchor is None:
        return []
    anchor_idx, lis_len = anchor
    if lis_len < 2 and anchor_idx > len(fetched_ids) * 2:
        return []
    fetched_set = set(fetched_ids)
    return [
        sid
        for sid in existing_order[:anchor_idx]
        if sid not in fetched_set and sid in seen_items
    ]


def find_body_lines(article_path: Path, sid: str) -> list[int]:
    """Return 1-based line numbers in article body (before ### 8.2) containing sid."""
    lines = article_path.read_text(encoding="utf-8").splitlines()
    hits: list[int] = []
    for idx, ln in enumerate(lines, start=1):
        if ln.startswith("### 8.2 "):
            break
        if sid in ln:
            hits.append(idx)
    return hits


def cmd_init(root: Path, seed_order_arg: str | None = None) -> int:
    p = paths_for(root)
    idx_meta, idx_items = parse_index_file(p["index"])
    art_meta, art_rows = parse_article_appendix(p["article"])

    prev_order: list[str] = []
    if p["seen"].exists():
        try:
            prev_data = json.loads(p["seen"].read_text(encoding="utf-8"))
            prev_order = [str(x) for x in prev_data.get("bookmark_order", [])]
        except Exception:
            prev_order = []

    items_map: dict[str, Any] = {}
    tech_count = 0
    for it in idx_items:
        sid = it["id"]
        rec = dict(it)
        if sid in art_rows:
            rec["table_summary"] = art_rows[sid]["table_summary"]
            rec["depth"] = art_rows[sid]["depth"]
        if rec["category"] == "编程与技术":
            tech_count += 1
        items_map[sid] = rec

    valid_ids = set(items_map.keys())
    if seed_order_arg:
        sp = Path(seed_order_arg)
        if not sp.is_absolute():
            sp = root / sp
        seeded = load_seed_order(sp, valid_ids)
        bookmark_order = merge_bookmark_order(prev_order, seeded, valid_ids) if prev_order else seeded
    else:
        bookmark_order = [sid for sid in prev_order if sid in valid_ids]

    seen_data = {
        "meta": {
            "min_date": idx_meta.get("min_date", "2026-06-08"),
            "max_date": idx_meta.get("max_date", today_cn()),
            "tech_min_date": art_meta.get("tech_min_date", "2026-08-14"),
            "tech_max_date": art_meta.get("tech_max_date", today_cn()),
            "last_refresh": idx_meta.get("last_refresh", today_cn()),
            "article_count": art_meta.get("article_count", 8),
            "total_count": len(idx_items),
            "tech_count": tech_count,
        },
        "bookmark_order": bookmark_order,
        "items": items_map,
    }
    p["data"].mkdir(parents=True, exist_ok=True)
    p["seen"].write_text(json.dumps(seen_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    outline = build_outline(p["article"], p["outline"])
    print(
        json.dumps(
            {
                "status": "OK",
                "total_count": len(idx_items),
                "tech_count": tech_count,
                "bookmark_order_len": len(bookmark_order),
                "outline_sections": len(outline["sections"]),
                "outline_bytes": p["outline"].stat().st_size,
            },
            ensure_ascii=False,
        )
    )
    return 0


def cmd_outline(root: Path) -> int:
    p = paths_for(root)
    outline = build_outline(p["article"], p["outline"])
    print(
        json.dumps(
            {
                "status": "OK",
                "total_lines": outline["total_lines"],
                "sections": len(outline["sections"]),
                "bytes": p["outline"].stat().st_size,
            },
            ensure_ascii=False,
        )
    )
    return 0


def run_opencli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["opencli", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
    )


def clean_pending(pending_dir: Path) -> None:
    if not pending_dir.exists():
        return
    for name in ("batch.json", "batch.md", "decisions.json"):
        fp = pending_dir / name
        if fp.exists():
            fp.unlink()
    for fp in pending_dir.glob("article_*.md"):
        fp.unlink()


def is_junk_reply(text: str) -> bool:
    s = text.strip()
    if len(s) < 25:
        return True
    low = s.lower()
    if "@bot" in low or "@grok" in low or "@readwise" in low or "@save2obsidian" in low:
        return True
    return False


def cmd_fetch(root: Path, limit: int, max_limit: int, no_threads: bool) -> int:
    p = paths_for(root)
    if not p["seen"].exists():
        cmd_init(root)
    seen = json.loads(p["seen"].read_text(encoding="utf-8"))
    seen_ids = set(seen["items"].keys())
    existing_order = [str(x) for x in seen.get("bookmark_order", [])]

    cur_limit = limit
    fetched_items: list[dict[str, Any]] = []
    new_raw: list[dict[str, Any]] = []

    while True:
        res = run_opencli(["twitter", "bookmarks", "--limit", str(cur_limit), "-f", "json"])
        if res.returncode != 0 and "[" not in res.stdout:
            err_msg = (res.stderr or res.stdout).strip()
            raise RuntimeError(f"opencli bookmarks failed: {err_msg[:400]}")
        fetched_items = parse_opencli_json(res.stdout)
        if not isinstance(fetched_items, list):
            raise RuntimeError("Unexpected bookmarks payload (expected JSON list)")

        new_raw = [it for it in fetched_items if str(it.get("id", "")) not in seen_ids]
        hit_existing = len(new_raw) < len(fetched_items)
        if hit_existing or len(fetched_items) < cur_limit or cur_limit >= max_limit:
            break
        cur_limit = min(cur_limit * 2, max_limit)

    fetched_ids = [str(it.get("id", "")) for it in fetched_items if it.get("id")]
    removed_ids = detect_window_removals(existing_order, fetched_ids, seen["items"])

    if not new_raw and not removed_ids:
        # Silently refresh bookmark_order only when there are no pending additions or removals
        refreshed_order = merge_bookmark_order(existing_order, fetched_ids, seen_ids)
        if refreshed_order != existing_order:
            seen["bookmark_order"] = refreshed_order
            p["seen"].write_text(json.dumps(seen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        clean_pending(p["pending"])
        print("NO_NEW_ITEMS")
        return 0

    p["pending"].mkdir(parents=True, exist_ok=True)
    clean_pending(p["pending"])

    rate_limited = False
    batch_items: list[dict[str, Any]] = []
    removed_items: list[dict[str, Any]] = []
    md_lines = [
        f"# 待处理 X 收藏增量批次（新增 {len(new_raw)} 条，检测到取消收藏 {len(removed_ids)} 条，拉取窗口 {cur_limit}）",
        "",
        "请阅读以下精简摘要，写入 `data/pending/decisions.json`（新增含 `id`, `category`, `subcategory`, `summary`, `table_summary`；取消收藏写 `{\"id\": \"...\", \"remove\": true}`），并按 `data/outline.json` 或下方提示行号局部编辑深度长文正文。",
        "",
    ]

    if removed_ids:
        md_lines.append("## 待移除的已取消收藏（共 {} 条）".format(len(removed_ids)))
        md_lines.append("")
        for sid in removed_ids:
            info = seen["items"][sid]
            body_lines = find_body_lines(p["article"], sid) if info.get("category") == "编程与技术" else []
            removed_items.append(
                {
                    "id": sid,
                    "author": info.get("author", ""),
                    "category": info.get("category"),
                    "subcategory": info.get("subcategory"),
                    "summary": info.get("summary", ""),
                    "body_lines": body_lines,
                }
            )
            loc = f"，深度长文正文引用行号：`{body_lines}`" if body_lines else ""
            sub_str = f" / {info['subcategory']}" if info.get("subcategory") else ""
            md_lines.append(
                f"- `{sid}` @{info.get('author', '')}（{info.get('category')}{sub_str}）：{info.get('summary', '')}{loc}"
            )
        md_lines.append("")

    if new_raw:
        md_lines.append("## 待收录的新增收藏（共 {} 条）".format(len(new_raw)))
        md_lines.append("")

    dates: list[str] = []
    for idx, it in enumerate(new_raw, start=1):
        sid = str(it["id"])
        author = it.get("author", "")
        text = (it.get("text") or "").strip()
        created_at = it.get("created_at", "")
        cn_date = to_cn_date(created_at)
        if cn_date:
            dates.append(cn_date)

        depth = "原帖正文（跳过线程）" if no_threads else "原帖正文（线程限流）"
        card_info = None
        quoted_info = None
        self_replies: list[str] = []
        top_replies: list[tuple[str, str]] = []

        if not no_threads and not rate_limited:
            tr = run_opencli(["twitter", "thread", sid, "--limit", "10", "-f", "json"])
            combined_err = f"{tr.stderr}\n{tr.stdout}"
            if "429" in combined_err or "rate-limited" in combined_err.lower():
                rate_limited = True
                depth = "原帖正文（线程限流）"
            elif tr.returncode == 0 and "[" in tr.stdout:
                try:
                    th = parse_opencli_json(tr.stdout)
                    if isinstance(th, list) and th:
                        depth = "完整线程"
                        root_post = th[0]
                        if root_post.get("card"):
                            c = root_post["card"]
                            card_info = {
                                k: c.get(k)
                                for k in ("title", "description", "url")
                                if c.get(k)
                            }
                        if root_post.get("quoted_tweet"):
                            q = root_post["quoted_tweet"]
                            quoted_info = {
                                "author": q.get("author", ""),
                                "text": (q.get("text") or "").strip()[:500],
                            }
                        for rep in th[1:]:
                            r_auth = rep.get("author", "")
                            r_txt = (rep.get("text") or "").replace("\n", " ").strip()
                            if r_auth == author:
                                self_replies.append(r_txt[:400])
                            elif not is_junk_reply(r_txt) and len(top_replies) < 3:
                                top_replies.append((r_auth, r_txt[:220]))
                except Exception:
                    pass

        article_title = None
        article_path_rel = None
        article_preview = None
        if not rate_limited and ("https://t.co/" in text or len(text) < 180):
            ar = run_opencli(["twitter", "article", sid, "-f", "json"])
            if ar.returncode == 0 and "[" in ar.stdout:
                try:
                    art_list = parse_opencli_json(ar.stdout)
                    if isinstance(art_list, list) and art_list:
                        art = art_list[0]
                        title = art.get("title") or ""
                        content = (art.get("content") or "").strip()
                        if content and not title.startswith("(Note"):
                            article_title = title
                            depth = "完整线程+长文" if depth == "完整线程" else "原帖+长文全文"
                            if len(content.encode("utf-8")) > 8192:
                                art_file = p["pending"] / f"article_{sid}.md"
                                art_file.write_text(f"# {title}\n\n{content}\n", encoding="utf-8")
                                article_path_rel = f"data/pending/article_{sid}.md"
                                article_preview = content[:600] + "\n...（完整长文已存至上方文件）"
                            else:
                                article_preview = content
                except Exception:
                    pass

        record = {
            "id": sid,
            "author": author,
            "created_at": created_at,
            "date_cn": cn_date,
            "url": f"https://x.com/{author}/status/{sid}",
            "text": text,
            "depth": depth,
            "card": card_info,
            "quoted_tweet": quoted_info,
            "self_replies": self_replies,
            "top_replies": [{"author": a, "text": t} for a, t in top_replies],
            "article_title": article_title,
            "article_file": article_path_rel,
        }
        batch_items.append(record)

        md_lines.append(f"## [{idx}] `{sid}` @{author} ({cn_date or created_at}) | {depth}")
        md_lines.append(text)
        if card_info:
            md_lines.append(f"- **链接卡片**：{json.dumps(card_info, ensure_ascii=False)}")
        if quoted_info:
            md_lines.append(f"- **引用 @{quoted_info['author']}**：{quoted_info['text']}")
        for sr in self_replies:
            md_lines.append(f"- **作者补充**：{sr}")
        for ra, rt in top_replies:
            md_lines.append(f"- **精选评论 @{ra}**：{rt}")
        if article_title:
            md_lines.append(f"- **X 长文**：《{article_title}》" + (f"（文件：`{article_path_rel}`）" if article_path_rel else ""))
            if article_preview:
                md_lines.append(article_preview)
        md_lines.append("")

    batch_payload = {
        "fetched_at": dt.datetime.now(TZ_CN).isoformat(timespec="seconds"),
        "window_limit": cur_limit,
        "rate_limited": rate_limited,
        "fetched_ids": fetched_ids,
        "items": batch_items,
        "removed_items": removed_items,
    }
    p["batch_json"].write_text(json.dumps(batch_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    p["batch_md"].write_text("\n".join(md_lines), encoding="utf-8")
    build_outline(p["article"], p["outline"])

    span = f"{min(dates)}..{max(dates)}" if dates else "none"
    print(
        json.dumps(
            {
                "status": "CHANGES_FOUND",
                "new_count": len(batch_items),
                "removed_count": len(removed_items),
                "date_span": span,
                "rate_limited": rate_limited,
                "batch_md": "data/pending/batch.md",
                "outline_json": "data/outline.json",
            },
            ensure_ascii=False,
        )
    )
    return 0


def load_decisions(decisions_path: Path) -> list[dict[str, Any]]:
    raw = json.loads(decisions_path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict):
        for key in ("decisions", "items"):
            if isinstance(raw.get(key), list):
                return raw[key]
    raise ValueError("decisions.json must be a JSON list of decision objects")


def update_index_markdown(
    index_path: Path,
    new_entries: list[dict[str, Any]],
    remove_ids: set[str],
    refresh_date: str,
    min_date: str,
    max_date: str,
    custom_refresh_msg: str | None = None,
) -> tuple[int, int]:
    """Insert new items, remove unbookmarked items, and recalculate all counts."""
    lines = index_path.read_text(encoding="utf-8").splitlines()

    # Remove lines matching remove_ids first
    removed_actual = 0
    if remove_ids:
        kept_lines: list[str] = []
        for ln in lines:
            um = STATUS_URL_RE.search(ln)
            if ln.startswith("- ") and um and um.group(2) in remove_ids:
                removed_actual += 1
                continue
            kept_lines.append(ln)
        lines = kept_lines

    existing_ids = set(re.findall(r"status/(\d+)", "\n".join(lines)))

    # Group insertions by target heading key: ("h3", subcat) or ("h2", cat)
    inserts_by_h3: dict[str, list[str]] = {}
    inserts_by_h2: dict[str, list[str]] = {}
    added_total = 0
    added_tech = 0

    for entry in new_entries:
        sid = str(entry["id"])
        if sid in existing_ids:
            continue
        author = entry["author"]
        line_str = f"- {entry['summary'].strip()} [原帖](https://x.com/{author}/status/{sid})"
        if entry["category"] == "编程与技术":
            inserts_by_h3.setdefault(entry["subcategory"], []).append(line_str)
            added_tech += 1
        else:
            inserts_by_h2.setdefault(entry["category"], []).append(line_str)
        added_total += 1
        existing_ids.add(sid)

    # First pass: insert new lines right after the blank line following matching heading
    out_lines: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        out_lines.append(line)
        m3 = H3_COUNT_RE.match(line)
        if m3 and m3.group(2) in inserts_by_h3:
            sub = m3.group(2)
            if i + 1 < len(lines) and lines[i + 1].strip() == "":
                out_lines.append(lines[i + 1])
                i += 1
            else:
                out_lines.append("")
            out_lines.extend(inserts_by_h3[sub])
            i += 1
            continue
        m2 = H2_COUNT_RE.match(line)
        if m2 and m2.group(2) in inserts_by_h2:
            cat = m2.group(2)
            if i + 1 < len(lines) and lines[i + 1].strip() == "":
                out_lines.append(lines[i + 1])
                i += 1
            else:
                out_lines.append("")
            out_lines.extend(inserts_by_h2[cat])
            i += 1
            continue
        i += 1

    # Second pass: count actual items per section and rewrite counts & metadata
    h2_counts: dict[str, int] = {}
    h3_counts: dict[str, int] = {}
    cur_h2 = None
    cur_h3 = None
    total_unique_ids: set[str] = set()
    for ln in out_lines:
        m2 = H2_COUNT_RE.match(ln)
        if m2:
            cur_h2 = m2.group(2)
            cur_h3 = None
            h2_counts[cur_h2] = 0
            continue
        m3 = H3_COUNT_RE.match(ln)
        if m3:
            cur_h3 = m3.group(2)
            h3_counts[cur_h3] = 0
            continue
        if ln.startswith("- ") and "status/" in ln and cur_h2:
            sid_m = STATUS_URL_RE.search(ln)
            if sid_m:
                total_unique_ids.add(sid_m.group(2))
            h2_counts[cur_h2] = h2_counts.get(cur_h2, 0) + 1
            if cur_h3:
                h3_counts[cur_h3] = h3_counts.get(cur_h3, 0) + 1

    total_n = len(total_unique_ids)
    final_lines: list[str] = []
    has_refresh_line = any(ln.startswith("- 最近增量刷新：") for ln in out_lines)

    if custom_refresh_msg is not None:
        refresh_msg = custom_refresh_msg
    elif added_total > 0 and removed_actual > 0:
        refresh_msg = f"- 最近增量刷新：{refresh_date}（新增 {added_total} 条，移除 {removed_actual} 条已取消收藏）"
    elif removed_actual > 0:
        refresh_msg = f"- 最近增量刷新：{refresh_date}（移除 {removed_actual} 条已取消收藏）"
    elif added_tech == added_total:
        refresh_msg = f"- 最近增量刷新：{refresh_date}（新增 {added_total} 条，均归属编程与技术）"
    else:
        refresh_msg = f"- 最近增量刷新：{refresh_date}（新增 {added_total} 条，其中编程与技术 {added_tech} 条）"

    for ln in out_lines:
        if ln.startswith("- 整理日期：") and not has_refresh_line:
            final_lines.append(ln)
            final_lines.append(refresh_msg)
            continue
        if ln.startswith("- 最近增量刷新："):
            final_lines.append(refresh_msg)
            continue
        if ln.startswith("- 帖子发布时间范围："):
            final_lines.append(f"- 帖子发布时间范围：{min_date} 至 {max_date}")
            continue
        if ln.startswith("- 已整理："):
            final_lines.append(f"- 已整理：{total_n} 条唯一帖子，每条附一句简介和原帖链接。")
            continue
        m2 = H2_COUNT_RE.match(ln)
        if m2:
            cat = m2.group(2)
            final_lines.append(f"{m2.group(1)}{cat}（{h2_counts.get(cat, 0)} 条）")
            continue
        m3 = H3_COUNT_RE.match(ln)
        if m3:
            sub = m3.group(2)
            final_lines.append(f"{m3.group(1)}{sub}（{h3_counts.get(sub, 0)} 条）")
            continue
        final_lines.append(ln)

    index_path.write_text("\n".join(final_lines) + "\n", encoding="utf-8")
    return total_n, h2_counts.get("编程与技术", 0)


def update_article_markdown(
    article_path: Path,
    new_tech_entries: list[dict[str, Any]],
    remove_tech_ids: set[str],
    refresh_date: str,
    tech_min_date: str,
    tech_max_date: str,
) -> tuple[int, int]:
    """Update metadata, counts, and Section 8.2 tables deterministically."""
    text = article_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # Remove matching rows from Section 8.2 first
    if remove_tech_ids:
        kept: list[str] = []
        in_82 = False
        for ln in lines:
            if ln.startswith("### 8.2 "):
                in_82 = True
            if in_82:
                rm = TABLE_ROW_RE.match(ln)
                if rm and rm.group(3) in remove_tech_ids:
                    continue
            kept.append(ln)
        lines = kept

    # Locate existing IDs in Section 8.2 to stay idempotent
    sec82_idx = next(i for i, l in enumerate(lines) if l.startswith("### 8.2 "))
    existing_table_ids = set(re.findall(r"`(\d{15,})`", "\n".join(lines[sec82_idx:])))

    inserts_by_sub: dict[str, list[dict[str, Any]]] = {}
    for entry in new_tech_entries:
        sid = str(entry["id"])
        if sid in existing_table_ids:
            continue
        inserts_by_sub.setdefault(entry["subcategory"], []).append(entry)
        existing_table_ids.add(sid)

    # First pass: insert new table rows after header separator `|---|---|---|---|---|---|`
    out_lines: list[str] = []
    cur_sub: str | None = None
    in_82 = False
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("### 8.2 "):
            in_82 = True
        out_lines.append(ln)
        if in_82:
            m4 = H4_TECH_RE.match(ln)
            if m4:
                cur_sub = m4.group(2)
            elif ln.startswith("|---") and cur_sub and cur_sub in inserts_by_sub:
                for e in inserts_by_sub[cur_sub]:
                    tsum = e["table_summary"].replace("|", "\\|").strip()
                    depth = e["depth"]
                    sid = str(e["id"])
                    author = e["author"]
                    out_lines.append(
                        f"| 0 | `@{author}` | `{sid}` | {tsum} | {depth} | [原帖](https://x.com/{author}/status/{sid}) |"
                    )
                del inserts_by_sub[cur_sub]
        i += 1

    # Second pass: count rows per subtable, compute depth/article stats, and renumber 1..N
    sub_counts: dict[str, int] = {}
    full_thread_cnt = 0
    rate_limited_cnt = 0
    article_count = 0
    cur_sub = None
    in_82 = False
    seq = 0

    for idx_ln, ln in enumerate(out_lines):
        if ln.startswith("### 8.2 "):
            in_82 = True
            continue
        if not in_82:
            continue
        m4 = H4_TECH_RE.match(ln)
        if m4:
            cur_sub = m4.group(2)
            sub_counts[cur_sub] = 0
            continue
        rm = TABLE_ROW_RE.match(ln)
        if rm and cur_sub:
            seq += 1
            sub_counts[cur_sub] = sub_counts.get(cur_sub, 0) + 1
            _, author, sid, tsum, depth, url = rm.groups()
            if "完整线程" in depth:
                full_thread_cnt += 1
            else:
                rate_limited_cnt += 1
            if "长文" in depth:
                article_count += 1
            out_lines[idx_ln] = f"| {seq} | `@{author}` | `{sid}` | {tsum} | {depth} | [原帖]({url}) |"

    tech_total = seq
    # Third pass: update headings & metadata strings
    in_82 = False
    for idx_ln, ln in enumerate(out_lines):
        if ln.startswith("- **整理与成文日期**："):
            base_date = ln.split("：", 1)[1].split("（", 1)[0].strip()
            out_lines[idx_ln] = f"- **整理与成文日期**：{base_date}（最近增量更新：{refresh_date}）"
        elif ln.startswith("- **原始素材来源**："):
            out_lines[idx_ln] = (
                f"- **原始素材来源**：[X 收藏主题整理（2026-11-30）](./{INDEX_FILENAME}) "
                f"中“编程与技术”分类下的全部 **{tech_total} 条唯一帖子**（发布时间跨度：{tech_min_date} 至 {tech_max_date}）"
            )
        elif ln.startswith("- **采集与还原深度**："):
            out_lines[idx_ln] = (
                f"- **采集与还原深度**：通过 `opencli` 完整获取全部 {tech_total} 条原帖正文；其中 **{full_thread_cnt} 条**附带完整讨论串、"
                f"引用推文与链接卡片，**{article_count} 篇**以 X Article 形态发布的深度长文已读取全文，另 **{rate_limited_cnt} 条**因平台 "
                "`TweetDetail` 接口 429 限流仅获取原帖正文及原始索引元数据，未抓取后续评论串。"
            )
        elif ln.startswith("从这 ") and "篇一线实践者" in ln:
            out_lines[idx_ln] = re.sub(r"从这 \d+ 篇", f"从这 {tech_total} 篇", ln, count=1)
        elif ln.startswith("综合上述 ") and "篇一线实践与长文" in ln:
            out_lines[idx_ln] = re.sub(r"综合上述 \d+ 篇", f"综合上述 {tech_total} 篇", ln, count=1)
        elif ln.startswith("### 8.2 "):
            in_82 = True
            out_lines[idx_ln] = f"### 8.2 数据采集说明与 {tech_total} 条参考来源完整索引"
        elif in_82 and ln.startswith("- **覆盖范围核查**："):
            out_lines[idx_ln] = (
                f"- **覆盖范围核查**：本索引完整收录 [X 收藏主题整理（2026-11-30）](./{INDEX_FILENAME})"
                f"（含 {refresh_date} 增量刷新）中“编程与技术”分类下的全部 **{tech_total} 条唯一帖子**，按原分类七大子主题顺序排列，每一条均可点击跳转原帖核验。"
            )
        elif in_82 and ln.startswith("- **采集边界透明标注**："):
            out_lines[idx_ln] = (
                f"- **采集边界透明标注**：全部 {tech_total} 条均通过 `opencli twitter bookmarks` 获取完整原帖正文；标记“完整线程”的 {full_thread_cnt} 条"
                f"额外抓取了回复讨论串、引用推文与链接卡片（其中 {article_count} 篇 X 长文另通过 `opencli twitter article` 获取完整长文）；"
                f"其余 {rate_limited_cnt} 条因触发早期批量 `TweetDetail` 429 频控限制，仅基于原帖完整正文、X 长文/Note（若适用）及原索引摘要整合，未展开评论串讨论。"
            )
        elif in_82:
            m4 = H4_TECH_RE.match(ln)
            if m4:
                sub = m4.group(2)
                out_lines[idx_ln] = f"{m4.group(1)}{sub}（{sub_counts.get(sub, 0)} 条）"

    article_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    return tech_total, article_count


def commit_changes(
    root: Path,
    seen_data: dict[str, Any],
    validated_entries: list[dict[str, Any]],
    remove_ids: list[str],
    dry_run: bool,
    skipped_seen: list[str] | None = None,
    skipped_missing: list[str] | None = None,
    window_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Validate body state and atomically apply additions and/or removals."""
    p = paths_for(root)
    skipped_seen = skipped_seen or []
    skipped_missing = skipped_missing or []

    new_tech = [e for e in validated_entries if e["category"] == "编程与技术"]
    remove_set = set(remove_ids)
    remove_tech = {sid for sid in remove_set if seen_data["items"].get(sid, {}).get("category") == "编程与技术"}

    # Validate article body (before ### 8.2): new tech IDs must be present; removed tech IDs must be absent
    if new_tech or remove_tech:
        art_text = p["article"].read_text(encoding="utf-8")
        body_part = art_text.split("### 8.2 ", 1)[0]
        missing_body = [e["id"] for e in new_tech if e["id"] not in body_part]
        if missing_body:
            raise ValueError(
                f"Tech IDs not yet integrated into article body (before ### 8.2): {missing_body}"
            )
        lingering: dict[str, list[int]] = {}
        for sid in sorted(remove_tech):
            hits = find_body_lines(p["article"], sid)
            if hits:
                lingering[sid] = hits
        if lingering:
            raise ValueError(
                f"Removed tech IDs still referenced in article body (clean these lines first): {lingering}"
            )

    if dry_run:
        return {
            "status": "DRY_RUN_OK",
            "to_add": len(validated_entries),
            "to_add_tech": len(new_tech),
            "to_remove": len(remove_set),
            "to_remove_tech": len(remove_tech),
            "skipped_already_seen": skipped_seen,
            "skipped_not_found": skipped_missing,
        }

    if not validated_entries and not remove_set:
        return {
            "status": "APPLIED",
            "added": 0,
            "added_tech": 0,
            "removed": 0,
            "removed_tech": 0,
            "skipped_already_seen": skipped_seen,
            "skipped_not_found": skipped_missing,
            "total_count": seen_data["meta"].get("total_count", len(seen_data["items"])),
            "tech_count": seen_data["meta"].get("tech_count", 0),
        }

    meta = seen_data["meta"]
    refresh_date = today_cn()
    all_dates = [d for d in [meta.get("min_date"), meta.get("max_date")] + [e["date_cn"] for e in validated_entries] if d]
    min_date = min(all_dates) if all_dates else refresh_date
    max_date = max(all_dates) if all_dates else refresh_date

    tech_dates = [d for d in [meta.get("tech_min_date"), meta.get("tech_max_date")] + [e["date_cn"] for e in new_tech] if d]
    tech_min = min(tech_dates) if tech_dates else refresh_date
    tech_max = max(tech_dates) if tech_dates else refresh_date

    total_n, tech_n = update_index_markdown(
        p["index"], validated_entries, remove_set, refresh_date, min_date, max_date
    )
    article_count = int(meta.get("article_count", 8))
    if new_tech or remove_tech:
        tech_n, article_count = update_article_markdown(
            p["article"], new_tech, remove_tech, refresh_date, tech_min, tech_max
        )

    for sid in remove_set:
        seen_data["items"].pop(sid, None)
    if "bookmark_order" in seen_data:
        seen_data["bookmark_order"] = [
            sid for sid in seen_data["bookmark_order"] if sid not in remove_set
        ]

    new_order_prefix: list[str] = []
    for e in validated_entries:
        rec = {
            "id": e["id"],
            "author": e["author"],
            "category": e["category"],
            "subcategory": e["subcategory"],
            "summary": e["summary"],
        }
        if e["category"] == "编程与技术":
            rec["table_summary"] = e["table_summary"]
            rec["depth"] = e["depth"]
        seen_data["items"][e["id"]] = rec
        new_order_prefix.append(e["id"])

    if window_ids:
        seen_data["bookmark_order"] = merge_bookmark_order(
            seen_data.get("bookmark_order", []),
            [str(sid) for sid in window_ids],
            set(seen_data["items"].keys()),
        )
    elif new_order_prefix:
        old_order = [sid for sid in seen_data.get("bookmark_order", []) if sid not in set(new_order_prefix)]
        seen_data["bookmark_order"] = new_order_prefix + old_order

    seen_data["meta"] = {
        "min_date": min_date,
        "max_date": max_date,
        "tech_min_date": tech_min,
        "tech_max_date": tech_max,
        "last_refresh": refresh_date,
        "article_count": article_count,
        "total_count": total_n,
        "tech_count": tech_n,
    }
    p["seen"].write_text(json.dumps(seen_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_outline(p["article"], p["outline"])

    return {
        "status": "APPLIED",
        "added": len(validated_entries),
        "added_tech": len(new_tech),
        "removed": len(remove_set),
        "removed_tech": len(remove_tech),
        "skipped_already_seen": skipped_seen,
        "skipped_not_found": skipped_missing,
        "total_count": total_n,
        "tech_count": tech_n,
    }


def cmd_apply(root: Path, decisions_arg: str | None, dry_run: bool) -> int:
    p = paths_for(root)
    dec_path = Path(decisions_arg) if decisions_arg else p["decisions"]
    if not dec_path.is_absolute():
        dec_path = root / dec_path

    if not dec_path.exists() and not p["batch_json"].exists():
        print("ALREADY_APPLIED_OR_EMPTY")
        return 0
    if not dec_path.exists():
        raise FileNotFoundError(f"decisions file not found: {dec_path}")
    if not p["batch_json"].exists():
        raise FileNotFoundError(f"batch.json not found: {p['batch_json']}")

    if not p["seen"].exists():
        cmd_init(root)

    seen_data = json.loads(p["seen"].read_text(encoding="utf-8"))
    batch_data = json.loads(p["batch_json"].read_text(encoding="utf-8"))
    batch_map = {str(it["id"]): it for it in batch_data.get("items", [])}
    decisions = load_decisions(dec_path)

    validated_entries: list[dict[str, Any]] = []
    remove_ids: list[str] = []
    skipped_seen: list[str] = []
    skipped_missing: list[str] = []

    for dec in decisions:
        if dec.get("skip"):
            continue
        sid = str(dec.get("id", "")).strip()
        if not sid:
            raise ValueError(f"Decision missing id: {dec}")
        if dec.get("remove"):
            if sid in seen_data["items"]:
                if sid not in remove_ids:
                    remove_ids.append(sid)
            else:
                skipped_missing.append(sid)
            continue
        if sid in seen_data["items"]:
            skipped_seen.append(sid)
            continue
        if sid not in batch_map:
            raise ValueError(f"Decision id {sid} not found in batch.json")
        cat = dec.get("category")
        if cat not in CATEGORIES:
            raise ValueError(f"Invalid category {cat!r} for id {sid}; expected one of {CATEGORIES}")
        sub = dec.get("subcategory")
        if cat == "编程与技术":
            if sub not in TECH_SUBCATEGORIES:
                raise ValueError(f"Invalid tech subcategory {sub!r} for id {sid}; expected one of {TECH_SUBCATEGORIES}")
            if not dec.get("table_summary"):
                raise ValueError(f"Missing table_summary for tech id {sid}")
        else:
            sub = None
        if not dec.get("summary"):
            raise ValueError(f"Missing summary for id {sid}")

        b_item = batch_map[sid]
        validated_entries.append(
            {
                "id": sid,
                "author": b_item["author"],
                "date_cn": b_item.get("date_cn"),
                "depth": b_item.get("depth", "原帖正文（线程限流）"),
                "article_title": b_item.get("article_title"),
                "category": cat,
                "subcategory": sub,
                "summary": dec["summary"].strip(),
                "table_summary": (dec.get("table_summary") or "").strip(),
            }
        )

    res = commit_changes(
        root,
        seen_data,
        validated_entries,
        remove_ids,
        dry_run,
        skipped_seen=skipped_seen,
        skipped_missing=skipped_missing,
        window_ids=batch_data.get("fetched_ids"),
    )
    if not dry_run:
        clean_pending(p["pending"])
    print(json.dumps(res, ensure_ascii=False))
    return 0


def cmd_remove(root: Path, ids: list[str], dry_run: bool) -> int:
    p = paths_for(root)
    if not p["seen"].exists():
        cmd_init(root)
    seen_data = json.loads(p["seen"].read_text(encoding="utf-8"))

    remove_ids: list[str] = []
    skipped_missing: list[str] = []
    for raw_id in ids:
        sid = str(raw_id).strip().rstrip("/")
        if "/" in sid:
            sid = sid.rsplit("/", 1)[-1]
        if not sid:
            continue
        if sid in seen_data["items"]:
            if sid not in remove_ids:
                remove_ids.append(sid)
        else:
            skipped_missing.append(sid)

    res = commit_changes(
        root,
        seen_data,
        [],
        remove_ids,
        dry_run,
        skipped_missing=skipped_missing,
    )
    if not dry_run and p["batch_json"].exists():
        try:
            b = json.loads(p["batch_json"].read_text(encoding="utf-8"))
            if not b.get("items") and all(
                r["id"] in set(remove_ids) or r["id"] not in seen_data["items"]
                for r in b.get("removed_items", [])
            ):
                clean_pending(p["pending"])
        except Exception:
            pass
    print(json.dumps(res, ensure_ascii=False))
    return 0


def cmd_reclassify(root: Path, file_arg: str, dry_run: bool) -> int:
    """Reclassify existing bookmarks cleanly across index, article, and seen_ids."""
    p = paths_for(root)
    if not p["seen"].exists():
        cmd_init(root)

    file_path = Path(file_arg)
    if not file_path.is_absolute():
        file_path = (root / file_path).resolve()
    if not file_path.exists():
        raise FileNotFoundError(f"Reclassify file not found: {file_path}")

    seen_data = json.loads(p["seen"].read_text(encoding="utf-8"))
    raw_entries = load_decisions(file_path)

    entries: list[dict[str, Any]] = []
    seen_req_ids: set[str] = set()
    for item in raw_entries:
        sid = str(item.get("id", "")).strip()
        if not sid:
            raise ValueError(f"Reclassify entry missing id: {item}")
        if sid in seen_req_ids:
            raise ValueError(f"Duplicate id in reclassify file: {sid}")
        seen_req_ids.add(sid)
        if sid not in seen_data["items"]:
            raise ValueError(f"Reclassify id {sid} not found in seen_ids.json")

        cat = item.get("category")
        if cat not in CATEGORIES:
            raise ValueError(f"Invalid category {cat!r} for id {sid}; expected one of {CATEGORIES}")
        sub = item.get("subcategory")
        if cat == "编程与技术":
            if sub not in TECH_SUBCATEGORIES:
                raise ValueError(f"Invalid tech subcategory {sub!r} for id {sid}; expected one of {TECH_SUBCATEGORIES}")
            if not (item.get("table_summary") or "").strip():
                raise ValueError(f"Missing table_summary for tech id {sid}")
        else:
            sub = None

        summary = (item.get("summary") or "").strip()
        if not summary:
            raise ValueError(f"Missing summary for id {sid}")

        old = seen_data["items"][sid]
        depth = str(item.get("depth") or old.get("depth") or "完整线程").strip()
        entries.append(
            {
                "id": sid,
                "author": old["author"],
                "category": cat,
                "subcategory": sub,
                "summary": summary,
                "table_summary": (item.get("table_summary") or "").strip(),
                "depth": depth,
            }
        )

    reclass_ids = {e["id"] for e in entries}
    added_to_tech = [
        e
        for e in entries
        if e["category"] == "编程与技术"
        and seen_data["items"][e["id"]].get("category") != "编程与技术"
    ]
    removed_from_tech = {
        e["id"]
        for e in entries
        if e["category"] != "编程与技术"
        and seen_data["items"][e["id"]].get("category") == "编程与技术"
    }
    updated_tech = [
        e
        for e in entries
        if e["category"] == "编程与技术"
        and seen_data["items"][e["id"]].get("category") == "编程与技术"
    ]

    if added_to_tech or removed_from_tech:
        art_text = p["article"].read_text(encoding="utf-8")
        body_part = art_text.split("### 8.2 ", 1)[0]
        missing_body = [e["id"] for e in added_to_tech if e["id"] not in body_part]
        if missing_body:
            raise ValueError(
                f"Newly tech-classified IDs not yet integrated into article body (before ### 8.2): {missing_body}"
            )
        lingering = {
            sid: find_body_lines(p["article"], sid)
            for sid in sorted(removed_from_tech)
            if find_body_lines(p["article"], sid)
        }
        if lingering:
            raise ValueError(
                f"IDs moved out of tech still referenced in article body: {lingering}"
            )

    if dry_run:
        print(
            json.dumps(
                {
                    "status": "DRY_RUN_OK",
                    "reclassified": len(entries),
                    "added_to_tech": len(added_to_tech),
                    "removed_from_tech": len(removed_from_tech),
                    "updated_tech": len(updated_tech),
                },
                ensure_ascii=False,
            )
        )
        return 0

    meta = seen_data["meta"]
    refresh_date = today_cn()
    min_date = meta.get("min_date") or refresh_date
    max_date = meta.get("max_date") or refresh_date
    tech_min = meta.get("tech_min_date") or min_date
    tech_max = meta.get("tech_max_date") or max_date

    custom_refresh_msg = (
        f"- 最近增量刷新：{refresh_date}（核实重分类 {len(entries)} 条，其中归入编程与技术 {len(added_to_tech)} 条）"
    )
    total_n, tech_n = update_index_markdown(
        p["index"],
        entries,
        reclass_ids,
        refresh_date,
        min_date,
        max_date,
        custom_refresh_msg=custom_refresh_msg,
    )

    article_count = int(meta.get("article_count", 0))
    if added_to_tech or removed_from_tech or updated_tech:
        tech_n, article_count = update_article_markdown(
            p["article"],
            added_to_tech + updated_tech,
            removed_from_tech | {e["id"] for e in updated_tech},
            refresh_date,
            tech_min,
            tech_max,
        )

    for e in entries:
        sid = e["id"]
        rec = {
            "id": sid,
            "author": e["author"],
            "category": e["category"],
            "subcategory": e["subcategory"],
            "summary": e["summary"],
        }
        if e["category"] == "编程与技术":
            rec["table_summary"] = e["table_summary"]
            rec["depth"] = e["depth"]
        seen_data["items"][sid] = rec

    seen_data["meta"]["last_refresh"] = refresh_date
    seen_data["meta"]["article_count"] = article_count
    seen_data["meta"]["total_count"] = total_n
    seen_data["meta"]["tech_count"] = tech_n
    p["seen"].write_text(json.dumps(seen_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_outline(p["article"], p["outline"])

    pending_dir = p["pending"].resolve()
    if file_path.parent.resolve() == pending_dir and file_path.exists():
        file_path.unlink()

    print(
        json.dumps(
            {
                "status": "RECLASSIFIED",
                "reclassified": len(entries),
                "added_to_tech": len(added_to_tech),
                "removed_from_tech": len(removed_from_tech),
                "updated_tech": len(updated_tech),
                "total_count": total_n,
                "tech_count": tech_n,
                "article_count": article_count,
            },
            ensure_ascii=False,
        )
    )
    return 0


def cmd_verify(root: Path) -> int:
    p = paths_for(root)
    errors: list[str] = []

    idx_text = p["index"].read_text(encoding="utf-8")
    idx_lines = idx_text.splitlines()
    all_idx_ids = re.findall(r"status/(\d+)", idx_text)
    if len(all_idx_ids) != len(set(all_idx_ids)):
        errors.append(f"Duplicate IDs in index: total={len(all_idx_ids)}, unique={len(set(all_idx_ids))}")

    # Verify section counts in index
    declared_counts: dict[str, int] = {}
    actual_counts: dict[str, int] = {}
    cur_h2 = None
    cur_h3 = None
    tech_ids: list[str] = []

    for ln in idx_lines:
        m2 = H2_COUNT_RE.match(ln)
        if m2:
            cur_h2 = m2.group(2)
            cur_h3 = None
            declared_counts[f"h2:{cur_h2}"] = int(m2.group(3))
            actual_counts[f"h2:{cur_h2}"] = 0
            continue
        m3 = H3_COUNT_RE.match(ln)
        if m3:
            cur_h3 = m3.group(2)
            declared_counts[f"h3:{cur_h3}"] = int(m3.group(3))
            actual_counts[f"h3:{cur_h3}"] = 0
            continue
        if ln.startswith("- ") and "status/" in ln and cur_h2:
            um = STATUS_URL_RE.search(ln)
            if not um:
                continue
            sid = um.group(2)
            actual_counts[f"h2:{cur_h2}"] += 1
            if cur_h3:
                actual_counts[f"h3:{cur_h3}"] += 1
            if cur_h2 == "编程与技术":
                tech_ids.append(sid)

    for key, exp in declared_counts.items():
        got = actual_counts.get(key, 0)
        if exp != got:
            errors.append(f"Index count mismatch {key}: declared={exp}, actual={got}")

    # Verify seen_ids.json
    if not p["seen"].exists():
        errors.append("Missing data/seen_ids.json")
        seen_items: dict[str, Any] = {}
    else:
        seen_data = json.loads(p["seen"].read_text(encoding="utf-8"))
        seen_items = seen_data.get("items", {})
        if set(seen_items.keys()) != set(all_idx_ids):
            only_idx = set(all_idx_ids) - set(seen_items.keys())
            only_seen = set(seen_items.keys()) - set(all_idx_ids)
            errors.append(f"seen_ids mismatch: only_in_index={sorted(only_idx)}, only_in_seen={sorted(only_seen)}")

    # Verify article
    art_text = p["article"].read_text(encoding="utf-8")
    if "### 8.2 " not in art_text:
        errors.append("Missing ### 8.2 section in article")
    else:
        body, appendix = art_text.split("### 8.2 ", 1)
        missing_body = [i for i in tech_ids if i not in body]
        missing_app = [i for i in tech_ids if i not in appendix]
        if missing_body:
            errors.append(f"Missing tech IDs in article body: {missing_body}")
        if missing_app:
            errors.append(f"Missing tech IDs in article 8.2 appendix: {missing_app}")

        # Ensure article body does not retain stale/unbookmarked status IDs
        body_status_ids = {sid for _, sid in STATUS_URL_RE.findall(body)}
        stale_body = sorted(body_status_ids - set(seen_items.keys()))
        if stale_body:
            errors.append(f"Unbookmarked/stale status IDs still referenced in article body: {stale_body}")

        row_nums: list[int] = []
        sub_decl: dict[str, int] = {}
        sub_act: dict[str, int] = {}
        cur_sub = None
        for ln in appendix.splitlines():
            m4 = H4_TECH_RE.match(ln)
            if m4:
                cur_sub = m4.group(2)
                sub_decl[cur_sub] = int(m4.group(3))
                sub_act[cur_sub] = 0
                continue
            rm = TABLE_ROW_RE.match(ln)
            if rm and cur_sub:
                row_nums.append(int(rm.group(1)))
                sub_act[cur_sub] += 1

        if row_nums != list(range(1, len(tech_ids) + 1)):
            errors.append(f"Appendix row numbers not sequential 1..{len(tech_ids)} (got len={len(row_nums)})")
        for sub, exp in sub_decl.items():
            if exp != sub_act.get(sub, 0):
                errors.append(f"Appendix subtable mismatch {sub}: declared={exp}, actual={sub_act.get(sub, 0)}")

    fences = re.findall(r"^```", art_text, flags=re.M)
    if len(fences) % 2 != 0:
        errors.append(f"Unclosed code fences in article: count={len(fences)}")

    for fname, content in (("index", idx_text), ("article", art_text)):
        for author, sid in STATUS_URL_RE.findall(content):
            if sid in seen_items and seen_items[sid]["author"] != author:
                errors.append(f"Author mismatch in {fname} for {sid}: {author} != {seen_items[sid]['author']}")

    result = {
        "status": "PASS" if not errors else "FAIL",
        "total_count": len(all_idx_ids),
        "tech_count": len(tech_ids),
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0 if not errors else 1


def main() -> int:
    default_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Incremental X bookmarks workflow CLI")
    parser.add_argument("--root", type=Path, default=default_root, help="Workspace root directory")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Bootstrap data/seen_ids.json and data/outline.json from existing markdown")
    p_init.add_argument("--seed-order", type=str, default=None, help="JSON/JSONL file with newest-first bookmark IDs")
    sub.add_parser("outline", help="Regenerate data/outline.json")

    p_fetch = sub.add_parser("fetch", help="Fetch new X bookmarks and detect window removals")
    p_fetch.add_argument("--limit", type=int, default=40)
    p_fetch.add_argument("--max-limit", type=int, default=200)
    p_fetch.add_argument("--no-threads", action="store_true")

    p_apply = sub.add_parser("apply", help="Apply decisions.json to index, article appendix, and seen_ids")
    p_apply.add_argument("--decisions", type=str, default=None)
    p_apply.add_argument("--dry-run", action="store_true")

    p_remove = sub.add_parser("remove", help="Remove unbookmarked IDs from index, article appendix, and seen_ids")
    p_remove.add_argument("ids", nargs="+", help="Tweet IDs or status URLs to remove")
    p_remove.add_argument("--dry-run", action="store_true")

    p_reclass = sub.add_parser("reclassify", help="Reclassify existing bookmarks across index, article, and seen_ids")
    p_reclass.add_argument("--file", required=True, help="JSON list file of reclassified entries")
    p_reclass.add_argument("--dry-run", action="store_true")

    sub.add_parser("verify", help="Verify counts, ID coverage, numbering, and links")

    args = parser.parse_args()
    root = args.root.resolve()

    if args.cmd == "init":
        return cmd_init(root, args.seed_order)
    if args.cmd == "outline":
        return cmd_outline(root)
    if args.cmd == "fetch":
        return cmd_fetch(root, args.limit, args.max_limit, args.no_threads)
    if args.cmd == "apply":
        return cmd_apply(root, args.decisions, args.dry_run)
    if args.cmd == "remove":
        return cmd_remove(root, args.ids, args.dry_run)
    if args.cmd == "reclassify":
        return cmd_reclassify(root, args.file, args.dry_run)
    if args.cmd == "verify":
        return cmd_verify(root)
    return 1


if __name__ == "__main__":
    sys.exit(main())
