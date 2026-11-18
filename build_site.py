import json
import os
import re

ROOT = r"d:\AcademicClaude"

COURSES = [
    {
        "id": "ai-capabilities-and-limitations",
        "step": 1,
        "title": "AI Capabilities and Limitations",
        "notes_file": "ai-capabilities-and-limitations-notes.md",
        "guide_file": "study-guides/ai-capabilities-and-limitations.md",
        "focus": "Bản chất LLM: Next Token Prediction, Knowledge, Working Memory, Steerability & Chẩn đoán lỗi.",
        "lessons_label": "13 bài học + 1 bài kiểm tra",
    },
    {
        "id": "ai-fluency-framework-foundations",
        "step": 2,
        "title": "AI Fluency: Framework and Foundations",
        "notes_file": "ai-fluency-framework-foundations-notes.md",
        "guide_file": "study-guides/ai-fluency-framework-foundations.md",
        "focus": "Khung năng lực 4D (Delegation, Description, Discernment, Diligence) & 6 kỹ thuật prompt cốt lõi.",
        "lessons_label": "12 chuyên đề",
    },
    {
        "id": "claude-101",
        "step": 3,
        "title": "Claude 101",
        "notes_file": "claude-101-notes.md",
        "guide_file": "study-guides/claude-101.md",
        "focus": "Làm chủ Claude Desktop/Web: Chat, Cowork, Code, Projects, Artifacts, Skills, Connectors.",
        "lessons_label": "13 bài học + 1 bài kiểm tra",
    },
    {
        "id": "claude-code-101",
        "step": 4,
        "title": "Claude Code 101",
        "notes_file": "claude-code-101-notes.md",
        "guide_file": "study-guides/claude-code-101.md",
        "focus": "CLI Coding Agent, agentic loop, quy trình Explore → Plan → Code → Commit, CLAUDE.md.",
        "lessons_label": "12 bài học + 1 bài kiểm tra",
    },
    {
        "id": "introduction-to-agent-skills",
        "step": 5,
        "title": "Introduction to Agent Skills",
        "notes_file": "introduction-to-agent-skills-notes.md",
        "guide_file": "study-guides/introduction-to-agent-skills.md",
        "focus": "Xây dựng Agent Skills, cấu hình SKILL.md, progressive disclosure, allowed-tools.",
        "lessons_label": "6 bài học",
    },
    {
        "id": "introduction-to-subagents",
        "step": 6,
        "title": "Introduction to Subagents",
        "notes_file": "introduction-to-subagents-notes.md",
        "guide_file": "study-guides/introduction-to-subagents.md",
        "focus": "Kiến trúc đa tác tử phân cấp, context isolation, 4 design patterns và least privilege.",
        "lessons_label": "4 bài học",
    },
    {
        "id": "claude-code-in-action",
        "step": 7,
        "title": "Claude Code in Action",
        "notes_file": "claude-code-in-action-notes.md",
        "guide_file": "study-guides/claude-code-in-action.md",
        "focus": "Phiên dài, permission modes, Hooks, automation, verification và Plugins.",
        "lessons_label": "9 bài học + 1 quiz",
    },
    {
        "id": "building-with-the-claude-api",
        "step": 8,
        "title": "Building with the Claude API",
        "notes_file": "building-with-the-claude-api-notes.md",
        "guide_file": "study-guides/building-with-the-claude-api.md",
        "focus": "Ứng dụng Claude API production: Prompt evaluation, Tool use, RAG, MCP, Vision, Agents.",
        "lessons_label": "67 bài học + 8 bài kiểm tra",
    },
]


def github_slug(text: str) -> str:
    # Strip markdown formatting like `code`, **bold**, links [text](url)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    s = re.sub(r"[`*_~]", "", s)
    s = s.strip().lower()
    # Replace spaces with hyphens, keep unicode letters/numbers, hyphens, underscores
    out = []
    for ch in s:
        if ch == " ":
            out.append("-")
        elif ch.isalnum() or ch in ("-", "_"):
            out.append(ch)
    return "".join(out)


def extract_headings(md_text: str):
    headings = []
    in_fence = False
    fence_char = ""
    slug_counts = {}
    for line in md_text.splitlines():
        stripped = line.lstrip()
        m_fence = re.match(r"^(`{3,}|~{3,})", stripped)
        if m_fence:
            marker = m_fence.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
            elif marker[0] == fence_char:
                in_fence = False
            continue
        if in_fence:
            continue
        m_h = re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        if m_h:
            level = len(m_h.group(1))
            raw_title = m_h.group(2).strip()
            clean_title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw_title)
            clean_title = re.sub(r"[`*_]", "", clean_title).strip()
            base_slug = github_slug(raw_title)
            count = slug_counts.get(base_slug, 0)
            slug_counts[base_slug] = count + 1
            slug = base_slug if count == 0 else f"{base_slug}-{count}"
            headings.append({"level": level, "title": clean_title, "slug": slug})
    return headings


def build():
    data = []
    for c in COURSES:
        notes_path = os.path.join(ROOT, c["notes_file"])
        guide_path = os.path.join(ROOT, c["guide_file"])
        with open(notes_path, "r", encoding="utf-8") as f:
            notes_md = f.read()
        with open(guide_path, "r", encoding="utf-8") as f:
            guide_md = f.read()

        data.append(
            {
                "id": c["id"],
                "step": c["step"],
                "title": c["title"],
                "focus": c["focus"],
                "lessons_label": c["lessons_label"],
                "notes_file": c["notes_file"],
                "guide_file": c["guide_file"],
                "notes_headings": extract_headings(notes_md),
                "guide_headings": extract_headings(guide_md),
                "notes_md": notes_md,
                "guide_md": guide_md,
            }
        )

    json_payload = json.dumps(data, ensure_ascii=False)
    # Escape </script> inside JSON just in case
    json_payload = json_payload.replace("</", "<\\/")

    html = HTML_TEMPLATE.replace("__COURSE_DATA_JSON__", json_payload)
    out_path = os.path.join(ROOT, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated {out_path} ({len(html):,} bytes, {len(data)} courses)")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Claude Academy — Toàn Bộ Tài Liệu &amp; Bản Đồ Học Tập</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;0,9..144,700;1,9..144,400&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    /* === THEME TOKENS (Dark Botanical + Paper & Ink) === */
    :root {
      --bg-base: #11100e;
      --bg-surface: #181613;
      --bg-elevated: #211e1a;
      --bg-hover: #2a2621;
      --bg-code: #141210;
      --border-subtle: rgba(232, 227, 218, 0.10);
      --border-strong: rgba(232, 227, 218, 0.20);
      --text-primary: #eee9e0;
      --text-secondary: #a8a095;
      --text-muted: #766f66;
      --accent: #d97757;
      --accent-soft: rgba(217, 119, 87, 0.14);
      --accent-gold: #d4a574;
      --accent-green: #7eb88a;
      --shadow-lg: 0 20px 50px rgba(0, 0, 0, 0.45);
      --font-display: 'Fraunces', Georgia, serif;
      --font-body: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
      --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
      --sidebar-w: 320px;
      --topbar-h: 60px;
    }

    html[data-theme="light"] {
      --bg-base: #faf7f2;
      --bg-surface: #ffffff;
      --bg-elevated: #f3efe7;
      --bg-hover: #eae4d8;
      --bg-code: #f5f2eb;
      --border-subtle: rgba(31, 29, 26, 0.10);
      --border-strong: rgba(31, 29, 26, 0.22);
      --text-primary: #1f1d1a;
      --text-secondary: #5c564e;
      --text-muted: #8a8278;
      --accent: #c25934;
      --accent-soft: rgba(194, 89, 52, 0.11);
      --accent-gold: #9d6f3c;
      --accent-green: #2d7a47;
      --shadow-lg: 0 18px 42px rgba(31, 29, 26, 0.10);
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      background: var(--bg-base);
      color: var(--text-primary);
      font-family: var(--font-body);
      font-size: 15.5px;
      line-height: 1.7;
      overflow-x: hidden;
      transition: background 0.25s ease, color 0.25s ease;
    }

    /* Ambient botanical glow */
    body::before {
      content: "";
      position: fixed;
      top: -180px;
      right: -120px;
      width: 560px;
      height: 560px;
      border-radius: 50%;
      background: radial-gradient(circle, var(--accent-soft) 0%, transparent 70%);
      pointer-events: none;
      z-index: 0;
    }

    /* === TOPBAR === */
    .topbar {
      position: fixed;
      top: 0; left: 0; right: 0;
      height: var(--topbar-h);
      background: color-mix(in srgb, var(--bg-surface) 88%, transparent);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border-subtle);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 18px;
      gap: 12px;
      z-index: 50;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      user-select: none;
      min-width: 0;
    }
    .brand-mark {
      width: 32px; height: 32px;
      border-radius: 9px;
      background: linear-gradient(135deg, var(--accent), var(--accent-gold));
      display: grid;
      place-items: center;
      color: #fff;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 17px;
      flex-shrink: 0;
    }
    .brand-text {
      font-family: var(--font-display);
      font-weight: 600;
      font-size: 17px;
      letter-spacing: -0.01em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .nav-tabs {
      display: flex;
      align-items: center;
      gap: 4px;
      background: var(--bg-elevated);
      padding: 4px;
      border-radius: 10px;
      border: 1px solid var(--border-subtle);
    }
    .nav-tab {
      border: none;
      background: transparent;
      color: var(--text-secondary);
      font-family: var(--font-body);
      font-size: 13.5px;
      font-weight: 600;
      padding: 6px 13px;
      border-radius: 7px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.18s ease;
      white-space: nowrap;
    }
    .nav-tab:hover { color: var(--text-primary); background: var(--bg-hover); }
    .nav-tab.active {
      background: var(--accent);
      color: #fff;
    }

    .topbar-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .icon-btn {
      border: 1px solid var(--border-subtle);
      background: var(--bg-elevated);
      color: var(--text-secondary);
      border-radius: 8px;
      padding: 6px 11px;
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.18s ease;
    }
    .icon-btn:hover {
      color: var(--text-primary);
      border-color: var(--border-strong);
      background: var(--bg-hover);
    }
    .icon-btn.active {
      border-color: var(--accent);
      color: var(--accent);
      background: var(--accent-soft);
    }
    .kbd {
      font-family: var(--font-mono);
      font-size: 11px;
      padding: 1px 5px;
      border-radius: 4px;
      background: var(--bg-base);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
    }

    /* === SHELL LAYOUT === */
    .app-shell {
      padding-top: var(--topbar-h);
      min-height: 100vh;
      position: relative;
      z-index: 1;
    }

    /* === COURSE MAP VIEW === */
    .map-view {
      max-width: 1280px;
      margin: 0 auto;
      padding: 36px 24px 80px;
      animation: stageIn 0.45s var(--ease-out-expo);
    }
    @keyframes stageIn {
      from { opacity: 0; transform: translateY(14px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .map-hero {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-end;
      gap: 20px;
      margin-bottom: 32px;
      padding-bottom: 24px;
      border-bottom: 1px solid var(--border-subtle);
    }
    .map-hero h1 {
      font-family: var(--font-display);
      font-size: clamp(28px, 4vw, 42px);
      line-height: 1.15;
      margin: 0 0 10px;
      letter-spacing: -0.02em;
    }
    .map-hero p {
      margin: 0;
      color: var(--text-secondary);
      max-width: 680px;
    }
    .stat-pills {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }
    .stat-pill {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 10px 16px;
      text-align: left;
    }
    .stat-pill strong {
      display: block;
      font-family: var(--font-display);
      font-size: 22px;
      color: var(--accent);
      line-height: 1.1;
    }
    .stat-pill span {
      font-size: 12px;
      color: var(--text-muted);
    }

    .map-section-title {
      font-family: var(--font-display);
      font-size: 22px;
      margin: 34px 0 16px;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .map-section-title .badge {
      font-family: var(--font-mono);
      font-size: 11.5px;
      padding: 3px 9px;
      border-radius: 999px;
      background: var(--accent-soft);
      color: var(--accent);
      font-weight: 600;
    }

    .course-map-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 18px;
    }
    .course-node {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 16px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      transition: transform 0.22s var(--ease-out-expo), border-color 0.22s ease, box-shadow 0.22s ease;
      position: relative;
      overflow: hidden;
    }
    .course-node:hover {
      transform: translateY(-3px);
      border-color: var(--accent);
      box-shadow: var(--shadow-lg);
    }
    .course-node-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
    }
    .step-badge {
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      color: var(--accent);
      background: var(--accent-soft);
      padding: 3px 9px;
      border-radius: 6px;
      flex-shrink: 0;
    }
    .lesson-count-tag {
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--text-muted);
    }
    .course-node h3 {
      font-family: var(--font-display);
      font-size: 20px;
      margin: 4px 0 6px;
      line-height: 1.25;
    }
    .course-node p {
      margin: 0;
      font-size: 13.8px;
      color: var(--text-secondary);
      line-height: 1.5;
    }

    .lesson-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      max-height: 148px;
      overflow-y: auto;
      padding-right: 4px;
    }
    .lesson-pill {
      font-size: 12px;
      padding: 4px 9px;
      border-radius: 6px;
      background: var(--bg-elevated);
      border: 1px solid var(--border-subtle);
      color: var(--text-secondary);
      cursor: pointer;
      transition: all 0.15s ease;
      text-align: left;
      max-width: 100%;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .lesson-pill:hover {
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--text-primary);
    }

    .course-node-actions {
      display: flex;
      gap: 8px;
      margin-top: auto;
      padding-top: 10px;
      border-top: 1px solid var(--border-subtle);
    }
    .btn-primary {
      flex: 1;
      border: none;
      background: var(--accent);
      color: #fff;
      font-family: var(--font-body);
      font-weight: 600;
      font-size: 13px;
      padding: 8px 12px;
      border-radius: 8px;
      cursor: pointer;
      transition: opacity 0.15s ease;
    }
    .btn-primary:hover { opacity: 0.9; }
    .btn-secondary {
      border: 1px solid var(--border-strong);
      background: transparent;
      color: var(--text-primary);
      font-family: var(--font-body);
      font-weight: 600;
      font-size: 13px;
      padding: 8px 12px;
      border-radius: 8px;
      cursor: pointer;
      transition: background 0.15s ease;
    }
    .btn-secondary:hover { background: var(--bg-hover); }

    /* === READER WORKSPACE (SIDEBAR + CONTENT) === */
    .reader-layout {
      display: flex;
      min-height: calc(100vh - var(--topbar-h));
    }

    .sidebar {
      width: var(--sidebar-w);
      flex-shrink: 0;
      background: var(--bg-surface);
      border-right: 1px solid var(--border-subtle);
      position: sticky;
      top: var(--topbar-h);
      height: calc(100vh - var(--topbar-h));
      overflow-y: auto;
      padding: 16px 12px 40px;
      transition: margin-left 0.25s var(--ease-out-expo);
    }
    .sidebar.collapsed {
      margin-left: calc(-1 * var(--sidebar-w));
    }

    .sidebar-section-label {
      font-family: var(--font-mono);
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      padding: 8px 10px 6px;
    }

    .sidebar-course {
      margin-bottom: 4px;
    }
    .sidebar-course-btn {
      width: 100%;
      border: none;
      background: transparent;
      color: var(--text-secondary);
      text-align: left;
      padding: 8px 10px;
      border-radius: 8px;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      font-family: var(--font-body);
      font-size: 13.5px;
      font-weight: 600;
      transition: all 0.15s ease;
    }
    .sidebar-course-btn:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }
    .sidebar-course-btn.active {
      background: var(--accent-soft);
      color: var(--accent);
    }
    .sidebar-step {
      font-family: var(--font-mono);
      font-size: 11px;
      width: 22px; height: 22px;
      border-radius: 6px;
      background: var(--bg-elevated);
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }
    .sidebar-course-btn.active .sidebar-step {
      background: var(--accent);
      color: #fff;
    }

    .sidebar-toc {
      margin: 4px 0 10px 14px;
      padding-left: 10px;
      border-left: 1px solid var(--border-subtle);
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .toc-item {
      border: none;
      background: transparent;
      color: var(--text-muted);
      text-align: left;
      font-family: var(--font-body);
      font-size: 12.5px;
      padding: 4px 8px;
      border-radius: 6px;
      cursor: pointer;
      line-height: 1.35;
      transition: all 0.12s ease;
    }
    .toc-item:hover {
      color: var(--text-primary);
      background: var(--bg-hover);
    }
    .toc-item.active {
      color: var(--accent);
      background: var(--accent-soft);
      font-weight: 600;
    }
    .toc-item.level-2 {
      padding-left: 16px;
      font-size: 12px;
    }

    /* === MAIN CONTENT AREA === */
    .reader-main {
      flex: 1;
      min-width: 0;
      padding: 28px 36px 96px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .reader-toolbar {
      width: 100%;
      max-width: 880px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 10px 14px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      margin-bottom: 24px;
    }
    .reader-breadcrumb {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      color: var(--text-secondary);
      flex-wrap: wrap;
    }
    .reader-breadcrumb strong { color: var(--text-primary); }
    .mode-switch {
      display: flex;
      gap: 4px;
      background: var(--bg-elevated);
      padding: 3px;
      border-radius: 8px;
    }
    .mode-btn {
      border: none;
      background: transparent;
      color: var(--text-secondary);
      font-size: 12.5px;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 6px;
      cursor: pointer;
    }
    .mode-btn.active {
      background: var(--bg-surface);
      color: var(--accent);
      box-shadow: 0 1px 3px rgba(0,0,0,0.18);
    }

    /* === MARKDOWN PROSE === */
    .prose {
      width: 100%;
      max-width: 880px;
      font-size: var(--prose-size, 16px);
      line-height: 1.78;
      animation: stageIn 0.3s var(--ease-out-expo);
    }
    .prose h1, .prose h2, .prose h3, .prose h4 {
      font-family: var(--font-display);
      color: var(--text-primary);
      scroll-margin-top: 84px;
      line-height: 1.28;
    }
    .prose h1 {
      font-size: clamp(23px, 3vw, 31px);
      margin: 44px 0 18px;
      padding: 0 0 12px 14px;
      border-bottom: 1px solid var(--border-strong);
      border-left: 4px solid var(--accent);
    }
    .prose h1:first-child { margin-top: 0; }
    .prose h2 {
      font-size: 21px;
      margin: 32px 0 12px;
      padding-top: 8px;
      color: var(--accent-gold);
    }
    .prose h3 {
      font-size: 17.5px;
      margin: 24px 0 10px;
      color: var(--text-primary);
    }
    .prose p {
      margin: 0 0 15px;
      color: var(--text-primary);
    }
    .prose strong {
      color: var(--text-primary);
      font-weight: 700;
    }
    .prose a {
      color: var(--accent);
      text-decoration: underline;
      text-underline-offset: 3px;
    }
    .prose ul, .prose ol {
      margin: 0 0 18px;
      padding-left: 24px;
    }
    .prose li {
      margin-bottom: 8px;
    }
    .prose li::marker {
      color: var(--accent);
      font-weight: 600;
    }
    .prose ul.task-list {
      list-style: none;
      padding-left: 4px;
    }
    .prose li.task-item {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 8px 12px;
      margin-bottom: 8px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      cursor: pointer;
      transition: border-color 0.15s ease, background 0.15s ease;
    }
    .prose li.task-item:hover {
      border-color: var(--accent);
    }
    .prose li.task-item input[type="checkbox"] {
      margin-top: 5px;
      width: 17px;
      height: 17px;
      accent-color: var(--accent);
      flex-shrink: 0;
      cursor: pointer;
    }
    .prose li.task-item.checked {
      opacity: 0.72;
      background: var(--bg-elevated);
    }
    .prose li.task-item.checked span {
      text-decoration: line-through;
    }

    /* Collapsible Answer Cards (<details>) */
    .prose details {
      margin: 16px 0 22px;
      background: var(--bg-surface);
      border: 1px solid var(--border-strong);
      border-radius: 14px;
      overflow: hidden;
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
    }
    .prose details summary {
      padding: 13px 16px;
      font-weight: 700;
      font-size: 15px;
      color: var(--accent);
      background: var(--accent-soft);
      cursor: pointer;
      user-select: none;
      list-style: none;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    .prose details summary::-webkit-details-marker { display: none; }
    .prose details summary::after {
      content: "Mở ▾";
      font-family: var(--font-mono);
      font-size: 11.5px;
      opacity: 0.85;
    }
    .prose details[open] summary::after {
      content: "Thu gọn ▴";
    }
    .prose details .details-body {
      padding: 16px 18px 8px;
      border-top: 1px solid var(--border-subtle);
    }

    .prose blockquote {
      margin: 18px 0;
      padding: 13px 18px;
      border-left: 4px solid var(--accent);
      background: var(--bg-surface);
      border-radius: 0 12px 12px 0;
      color: var(--text-secondary);
      border-top: 1px solid var(--border-subtle);
      border-right: 1px solid var(--border-subtle);
      border-bottom: 1px solid var(--border-subtle);
    }
    .prose blockquote p:last-child { margin-bottom: 0; }
    .prose hr {
      border: none;
      border-top: 1px solid var(--border-subtle);
      margin: 30px 0;
    }

    /* === PAIRED Q&A CARDS === */
    .qa-header-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin: 28px 0 14px;
    }
    .qa-header-row h2, .qa-header-row h3 {
      margin: 0 !important;
    }
    .qa-list {
      display: flex;
      flex-direction: column;
      gap: 14px;
      margin: 14px 0 28px;
    }
    .qa-card {
      background: var(--bg-surface);
      border: 1px solid var(--border-strong);
      border-radius: 14px;
      padding: 16px 18px;
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.10);
    }
    .qa-q {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      font-weight: 600;
      color: var(--text-primary);
      line-height: 1.6;
    }
    .qa-num {
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-weight: 700;
      color: #fff;
      background: var(--accent);
      padding: 2px 8px;
      border-radius: 6px;
      flex-shrink: 0;
      margin-top: 3px;
    }
    .qa-a {
      margin-top: 12px;
      padding: 11px 14px;
      background: var(--bg-elevated);
      border-left: 3px solid var(--accent-green);
      border-radius: 0 10px 10px 0;
      color: var(--text-secondary);
      font-size: 0.96em;
      line-height: 1.65;
    }
    .qa-a-label {
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--accent-green);
      display: block;
      margin-bottom: 4px;
    }
    .qa-list.hide-answers .qa-a {
      display: none;
    }
    .prose code {
      font-family: var(--font-mono);
      font-size: 0.88em;
      background: var(--bg-elevated);
      padding: 2px 6px;
      border-radius: 5px;
      border: 1px solid var(--border-subtle);
    }
    .code-wrap {
      position: relative;
      margin: 16px 0;
      border-radius: 12px;
      overflow: hidden;
      border: 1px solid var(--border-subtle);
      background: var(--bg-code);
    }
    .code-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 6px 12px;
      background: var(--bg-elevated);
      border-bottom: 1px solid var(--border-subtle);
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--text-muted);
    }
    .copy-code-btn {
      border: 1px solid var(--border-subtle);
      background: var(--bg-surface);
      color: var(--text-secondary);
      font-family: var(--font-body);
      font-size: 11.5px;
      padding: 2px 8px;
      border-radius: 5px;
      cursor: pointer;
    }
    .copy-code-btn:hover { color: var(--text-primary); }
    .code-wrap pre {
      margin: 0;
      padding: 14px 16px;
      overflow-x: auto;
      font-family: var(--font-mono);
      font-size: 13.5px;
      line-height: 1.55;
      color: var(--text-primary);
    }
    .code-wrap pre code {
      background: none;
      border: none;
      padding: 0;
      font-size: inherit;
    }

    .table-wrap {
      width: 100%;
      overflow-x: auto;
      margin: 18px 0;
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      background: var(--bg-surface);
    }
    .prose table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    .prose th, .prose td {
      padding: 10px 14px;
      border-bottom: 1px solid var(--border-subtle);
      text-align: left;
      vertical-align: top;
    }
    .prose th {
      background: var(--bg-elevated);
      font-weight: 600;
      color: var(--text-primary);
    }
    .prose tr:last-child td { border-bottom: none; }

    /* Raw Markdown view */
    .raw-md-box {
      width: 100%;
      max-width: 880px;
      background: var(--bg-code);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 20px;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.6;
      white-space: pre-wrap;
      word-break: break-word;
      color: var(--text-primary);
    }

    /* Slide-like Lesson Navigator Footer */
    .lesson-nav-bar {
      width: 100%;
      max-width: 880px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-top: 36px;
      padding-top: 20px;
      border-top: 1px solid var(--border-subtle);
    }
    .nav-jump-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 16px;
      border-radius: 10px;
      border: 1px solid var(--border-strong);
      background: var(--bg-surface);
      color: var(--text-primary);
      font-family: var(--font-body);
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
      max-width: 48%;
    }
    .nav-jump-btn:hover:not(:disabled) {
      border-color: var(--accent);
      background: var(--accent-soft);
    }
    .nav-jump-btn:disabled {
      opacity: 0.35;
      cursor: not-allowed;
    }
    .nav-jump-btn span {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    /* === SEARCH MODAL === */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.62);
      backdrop-filter: blur(6px);
      display: none;
      align-items: flex-start;
      justify-content: center;
      padding-top: 80px;
      z-index: 100;
    }
    .modal-backdrop.open { display: flex; }
    .search-modal {
      width: min(680px, 92vw);
      background: var(--bg-surface);
      border: 1px solid var(--border-strong);
      border-radius: 16px;
      box-shadow: var(--shadow-lg);
      overflow: hidden;
    }
    .search-input-row {
      display: flex;
      align-items: center;
      padding: 14px 16px;
      border-bottom: 1px solid var(--border-subtle);
      gap: 10px;
    }
    .search-input-row input {
      flex: 1;
      border: none;
      background: transparent;
      color: var(--text-primary);
      font-family: var(--font-body);
      font-size: 15.5px;
      outline: none;
    }
    .search-results {
      max-height: 420px;
      overflow-y: auto;
      padding: 8px;
    }
    .search-hit {
      width: 100%;
      border: none;
      background: transparent;
      text-align: left;
      padding: 10px 12px;
      border-radius: 10px;
      cursor: pointer;
      display: block;
      color: var(--text-primary);
    }
    .search-hit:hover { background: var(--bg-hover); }
    .search-hit-meta {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--accent);
      margin-bottom: 2px;
    }
    .search-hit-title {
      font-weight: 600;
      font-size: 14px;
      margin-bottom: 2px;
    }
    .search-hit-snippet {
      font-size: 12.5px;
      color: var(--text-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    /* === MOBILE BACKDROP & BOTTOM BAR === */
    .sidebar-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.55);
      z-index: 35;
    }
    .sidebar-backdrop.open { display: block; }

    .mobile-bottom-nav {
      display: none;
      position: fixed;
      bottom: 0; left: 0; right: 0;
      background: color-mix(in srgb, var(--bg-surface) 94%, transparent);
      backdrop-filter: blur(14px);
      border-top: 1px solid var(--border-subtle);
      padding: 6px 8px calc(6px + env(safe-area-inset-bottom));
      z-index: 55;
      justify-content: space-around;
      align-items: center;
      gap: 4px;
    }
    .mobile-nav-btn {
      flex: 1;
      border: none;
      background: transparent;
      color: var(--text-secondary);
      font-family: var(--font-body);
      font-size: 11px;
      font-weight: 600;
      padding: 6px 4px;
      border-radius: 8px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
      cursor: pointer;
    }
    .mobile-nav-btn .ico { font-size: 17px; line-height: 1; }
    .mobile-nav-btn.active {
      color: var(--accent);
      background: var(--accent-soft);
    }

    @media (max-width: 900px) {
      .topbar { padding: 0 12px; }
      .nav-tabs { display: none; }
      .kbd { display: none; }
      .mobile-bottom-nav { display: flex; }
      .app-shell { padding-bottom: 72px; }
      .sidebar {
        position: fixed;
        left: 0;
        top: var(--topbar-h);
        bottom: 58px;
        height: auto;
        width: min(84vw, 320px);
        z-index: 40;
        box-shadow: var(--shadow-lg);
      }
      .sidebar.collapsed {
        margin-left: calc(-1 * min(84vw, 320px));
      }
      .reader-main {
        padding: 16px 14px 90px;
      }
      .reader-toolbar {
        padding: 10px 12px;
        gap: 8px;
      }
      .prose {
        font-size: 15.5px;
        line-height: 1.75;
        overflow-wrap: anywhere;
      }
      .prose h1 { font-size: 22px; margin: 28px 0 12px; }
      .prose h2 { font-size: 18.5px; margin: 24px 0 10px; }
      .prose h3 { font-size: 16.5px; }
      .prose ul, .prose ol { padding-left: 20px; }
      .map-view { padding: 20px 14px 90px; }
      .course-map-grid { grid-template-columns: 1fr; gap: 14px; }
      .course-node { padding: 16px; }
      .lesson-pill { padding: 7px 11px; font-size: 12.5px; }
      .lesson-pills { max-height: 190px; }
      .stat-pills { width: 100%; }
      .stat-pill { flex: 1; padding: 8px 12px; }
      .lesson-nav-bar { flex-wrap: wrap; gap: 8px; }
      .nav-jump-btn { max-width: 100%; flex: 1 1 44%; padding: 10px 12px; font-size: 13px; }
      .hide-sm { display: none; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand" onclick="goView('map')" title="Về Bản đồ khóa học (M)">
      <div class="brand-mark">C</div>
      <div class="brand-text">Claude Academy Notes</div>
    </div>

    <nav class="nav-tabs">
      <button class="nav-tab active" id="tab-map" onclick="goView('map')">
        <span>🗺️</span><span>Bản đồ <span class="hide-sm">khóa học</span></span>
      </button>
      <button class="nav-tab" id="tab-notes" onclick="goView('notes')">
        <span>📚</span><span>Bài học <span class="hide-sm">chi tiết</span></span>
      </button>
      <button class="nav-tab" id="tab-guides" onclick="goView('guides')">
        <span>📝</span><span>Study Guides <span class="hide-sm">(Tóm tắt)</span></span>
      </button>
    </nav>

    <div class="topbar-actions">
      <button class="icon-btn" id="btn-sidebar" onclick="toggleSidebar()" title="Ẩn/hiện mục lục bên trái" style="display:none">
        ☰ <span class="hide-sm">Mục lục</span>
      </button>
      <button class="icon-btn" onclick="openSearch()" title="Tìm kiếm toàn bộ nội dung (/)">
        🔍 <span class="hide-sm">Tìm kiếm</span> <span class="kbd">/</span>
      </button>
      <button class="icon-btn" id="btn-theme" onclick="toggleTheme()" title="Đổi giao diện Sáng / Tối (T)">
        ☀️
      </button>
    </div>
  </header>

  <main class="app-shell" id="app"></main>
  <div class="sidebar-backdrop" id="sidebar-backdrop" onclick="toggleSidebar(false)"></div>

  <nav class="mobile-bottom-nav" aria-label="Điều hướng di động">
    <button class="mobile-nav-btn active" id="m-tab-map" onclick="goView('map')">
      <span class="ico">🗺️</span><span>Bản đồ</span>
    </button>
    <button class="mobile-nav-btn" id="m-tab-notes" onclick="goView('notes')">
      <span class="ico">📚</span><span>Bài học</span>
    </button>
    <button class="mobile-nav-btn" id="m-tab-guides" onclick="goView('guides')">
      <span class="ico">📝</span><span>Tóm tắt</span>
    </button>
    <button class="mobile-nav-btn" id="m-btn-toc" onclick="if(state.view==='map'){goView('notes');}else{toggleSidebar();}">
      <span class="ico">☰</span><span>Mục lục</span>
    </button>
  </nav>

  <div class="modal-backdrop" id="search-modal" onclick="if(event.target===this) closeSearch()">
    <div class="search-modal">
      <div class="search-input-row">
        <span>🔍</span>
        <input id="search-input" type="text" placeholder="Tìm bài học, khái niệm, lệnh, API, study guide..." oninput="runSearch(this.value)" />
        <button class="icon-btn" onclick="closeSearch()">ESC</button>
      </div>
      <div class="search-results" id="search-results"></div>
    </div>
  </div>

  <script id="course-data" type="application/json">__COURSE_DATA_JSON__</script>
  <script>
    /* === DATA & STATE === */
    const COURSES = JSON.parse(document.getElementById('course-data').textContent);

    const state = {
      view: 'map',           // 'map' | 'notes' | 'guides'
      courseId: COURSES[0].id,
      readMode: 'full',      // 'full' | 'lesson' | 'raw'
      lessonIndex: 0,        // used in 'lesson' mode
      sidebarOpen: window.innerWidth > 900,
      theme: localStorage.getItem('ca_theme') || 'dark',
      fontSize: Number(localStorage.getItem('ca_font_size')) || 16,
      checks: JSON.parse(localStorage.getItem('ca_checks') || '{}'),
    };

    document.documentElement.setAttribute('data-theme', state.theme);
    document.documentElement.style.setProperty('--prose-size', state.fontSize + 'px');
    updateThemeBtn();

    function changeFontSize(delta) {
      state.fontSize = Math.min(21, Math.max(13, state.fontSize + delta));
      localStorage.setItem('ca_font_size', String(state.fontSize));
      document.documentElement.style.setProperty('--prose-size', state.fontSize + 'px');
    }

    function toggleTaskCheck(key, el) {
      state.checks[key] = !state.checks[key];
      localStorage.setItem('ca_checks', JSON.stringify(state.checks));
      const li = el.closest('li.task-item');
      if (li) li.classList.toggle('checked', state.checks[key]);
    }

    function updateThemeBtn() {
      const btn = document.getElementById('btn-theme');
      btn.textContent = state.theme === 'dark' ? '☀️' : '🌙';
    }
    function toggleTheme() {
      state.theme = state.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', state.theme);
      localStorage.setItem('ca_theme', state.theme);
      updateThemeBtn();
    }

    function toggleSidebar(force) {
      state.sidebarOpen = typeof force === 'boolean' ? force : !state.sidebarOpen;
      const sb = document.getElementById('sidebar');
      const bd = document.getElementById('sidebar-backdrop');
      if (sb) sb.classList.toggle('collapsed', !state.sidebarOpen);
      if (bd) bd.classList.toggle('open', state.sidebarOpen && window.innerWidth <= 900 && state.view !== 'map');
    }

    /* === ZERO-DEPENDENCY VERBATIM MARKDOWN RENDERER === */
    function escapeHtml(str) {
      return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }

    function slugifyHeading(text) {
      let s = text.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/[`*_~]/g, '').trim().toLowerCase();
      let out = '';
      for (const ch of s) {
        if (ch === ' ') out += '-';
        else if (/[\p{L}\p{N}_-]/u.test(ch)) out += ch;
      }
      return out;
    }

    function renderInline(text) {
      // Extract inline code spans first so formatting inside `...` isn't touched
      const codeSpans = [];
      let processed = text.replace(/`([^`]+)`/g, (_, code) => {
        const idx = codeSpans.length;
        codeSpans.push(`<code>${escapeHtml(code)}</code>`);
        return `\u0000CODE${idx}\u0000`;
      });

      processed = escapeHtml(processed);

      // Links [label](url)
      processed = processed.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, url) => {
        const cleanUrl = url.trim();
        if (cleanUrl.startsWith('#')) {
          return `<a href="${cleanUrl}" onclick="return jumpAnchor('${cleanUrl.slice(1)}')">${label}</a>`;
        }
        if (cleanUrl.endsWith('.md') || cleanUrl.includes('.md#')) {
          return `<a href="${cleanUrl}" onclick="return openMdLink('${cleanUrl}')">${label}</a>`;
        }
        return `<a href="${cleanUrl}" target="_blank" rel="noopener noreferrer">${label}</a>`;
      });

      // Bold & Italic
      processed = processed.replace(/\*\*\*([^*]+)\*\*\*/g, '<strong><em>$1</em></strong>');
      processed = processed.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
      processed = processed.replace(/__([^_]+)__/g, '<strong>$1</strong>');
      processed = processed.replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>');
      processed = processed.replace(/~~([^~]+)~~/g, '<del>$1</del>');

      // Restore code spans
      processed = processed.replace(/\u0000CODE(\d+)\u0000/g, (_, i) => codeSpans[Number(i)]);
      return processed;
    }

    function renderMarkdown(mdText) {
      const lines = mdText.replace(/\r\n/g, '\n').split('\n');
      const out = [];
      const slugCounts = {};
      let i = 0;

      function nextSlug(rawTitle) {
        const base = slugifyHeading(rawTitle);
        const count = slugCounts[base] || 0;
        slugCounts[base] = count + 1;
        return count === 0 ? base : `${base}-${count}`;
      }

      function isTableSep(line) {
        return /^\s*\|?(\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?\s*$/.test(line);
      }

      function splitTableRow(line) {
        let s = line.trim();
        if (s.startsWith('|')) s = s.slice(1);
        if (s.endsWith('|')) s = s.slice(0, -1);
        return s.split('|').map(c => c.trim());
      }

      while (i < lines.length) {
        const line = lines[i];
        const trimmed = line.trim();

        // Blank line
        if (!trimmed) { i++; continue; }

        // Collapsible <details> block
        if (trimmed === '<details>') {
          i++;
          let summaryText = 'Xem chi tiết';
          const innerLines = [];
          while (i < lines.length) {
            const curTrim = lines[i].trim();
            if (curTrim === '</details>') { i++; break; }
            const sumMatch = curTrim.match(/^<summary>(.*?)<\/summary>$/);
            if (sumMatch) {
              summaryText = sumMatch[1];
            } else {
              innerLines.push(lines[i]);
            }
            i++;
          }
          out.push(
            `<details><summary>${renderInline(summaryText)}</summary>` +
            `<div class="details-body">${renderMarkdown(innerLines.join('\n'))}</div></details>`
          );
          continue;
        }

        // Fenced code block
        const fenceMatch = line.match(/^\s*(`{3,}|~{3,})(.*)$/);
        if (fenceMatch) {
          const fenceChar = fenceMatch[1][0];
          const fenceLen = fenceMatch[1].length;
          const lang = fenceMatch[2].trim();
          const codeLines = [];
          i++;
          while (i < lines.length) {
            const closeMatch = lines[i].match(new RegExp(`^\\s*${fenceChar}{${fenceLen},}\\s*$`));
            if (closeMatch) { i++; break; }
            codeLines.push(lines[i]);
            i++;
          }
          const codeText = codeLines.join('\n');
          const id = 'code-' + Math.random().toString(36).slice(2, 9);
          out.push(
            `<div class="code-wrap"><div class="code-head"><span>${escapeHtml(lang || 'code')}</span>` +
            `<button class="copy-code-btn" onclick="copyCode('${id}', this)">Copy</button></div>` +
            `<pre><code id="${id}">${escapeHtml(codeText)}</code></pre></div>`
          );
          continue;
        }

        // Heading
        const hMatch = line.match(/^(#{1,6})\s+(.+?)\s*$/);
        if (hMatch) {
          const level = hMatch[1].length;
          const raw = hMatch[2];
          const slug = nextSlug(raw);
          out.push(`<h${level} id="${slug}">${renderInline(raw)}</h${level}>`);
          i++;
          continue;
        }

        // Horizontal rule
        if (/^(\*{3,}|-{3,}|_{3,})\s*$/.test(trimmed)) {
          out.push('<hr />');
          i++;
          continue;
        }

        // Blockquote
        if (trimmed.startsWith('>')) {
          const bqLines = [];
          while (i < lines.length && lines[i].trim().startsWith('>')) {
            bqLines.push(lines[i].trim().replace(/^>\s?/, ''));
            i++;
          }
          out.push(`<blockquote>${renderMarkdown(bqLines.join('\n'))}</blockquote>`);
          continue;
        }

        // Table
        if (line.includes('|') && i + 1 < lines.length && isTableSep(lines[i + 1])) {
          const headers = splitTableRow(line);
          i += 2;
          const rows = [];
          while (i < lines.length && lines[i].trim() && lines[i].includes('|')) {
            rows.push(splitTableRow(lines[i]));
            i++;
          }
          let tbl = '<div class="table-wrap"><table><thead><tr>';
          headers.forEach(h => { tbl += `<th>${renderInline(h)}</th>`; });
          tbl += '</tr></thead><tbody>';
          rows.forEach(r => {
            tbl += '<tr>';
            headers.forEach((_, idx) => { tbl += `<td>${renderInline(r[idx] || '')}</td>`; });
            tbl += '</tr>';
          });
          tbl += '</tbody></table></div>';
          out.push(tbl);
          continue;
        }

        // Lists (unordered / ordered with nesting)
        if (/^\s*([-*+]|\d+\.)\s+/.test(line)) {
          const listRes = parseList(lines, i);
          out.push(listRes.html);
          i = listRes.nextIndex;
          continue;
        }

        // Paragraph
        const pLines = [];
        while (i < lines.length) {
          const cur = lines[i];
          const curTrim = cur.trim();
          if (!curTrim) break;
          if (/^\s*(`{3,}|~{3,})/.test(cur)) break;
          if (/^#{1,6}\s+/.test(cur)) break;
          if (/^(\*{3,}|-{3,}|_{3,})\s*$/.test(curTrim)) break;
          if (curTrim.startsWith('>')) break;
          if (/^\s*([-*+]|\d+\.)\s+/.test(cur)) break;
          if (cur.includes('|') && i + 1 < lines.length && isTableSep(lines[i + 1])) break;
          // Handle markdown trailing backslash line break
          if (cur.endsWith('\\')) {
            pLines.push(cur.slice(0, -1) + '<br/>');
          } else {
            pLines.push(cur);
          }
          i++;
        }
        out.push(`<p>${renderInline(pLines.join(' ').replace(/<br\/> /g, '<br/>'))}</p>`);
      }

      return out.join('\n');
    }

    function parseList(lines, startIdx) {
      const firstMatch = lines[startIdx].match(/^(\s*)([-*+]|\d+\.)\s+(.*)$/);
      const baseIndent = firstMatch[1].length;
      const isOrdered = /^\d+\./.test(firstMatch[2]);
      const tag = isOrdered ? 'ol' : 'ul';
      let isTaskList = false;
      let itemsHtml = '';
      let i = startIdx;

      while (i < lines.length) {
        const m = lines[i].match(/^(\s*)([-*+]|\d+\.)\s+(.*)$/);
        if (!m) break;
        const indent = m[1].length;
        if (indent < baseIndent) break;
        if (indent > baseIndent) {
          const sub = parseList(lines, i);
          itemsHtml += sub.html;
          i = sub.nextIndex;
          continue;
        }
        let itemText = m[3];
        i++;
        // Continuation lines or nested lists
        while (i < lines.length) {
          const nextLine = lines[i];
          if (!nextLine.trim()) {
            // Check if next non-blank line is indented list item
            if (i + 1 < lines.length && /^\s+([-*+]|\d+\.)\s+/.test(lines[i + 1])) {
              i++;
              continue;
            }
            break;
          }
          const nextList = nextLine.match(/^(\s*)([-*+]|\d+\.)\s+/);
          if (nextList) {
            if (nextList[1].length > baseIndent) {
              const sub = parseList(lines, i);
              itemText += '\n' + sub.html;
              i = sub.nextIndex;
              continue;
            }
            break;
          }
          if (/^\s{2,}/.test(nextLine) && !/^\s*(`{3,}|~{3,})/.test(nextLine)) {
            itemText += ' ' + nextLine.trim();
            i++;
          } else {
            break;
          }
        }
        const taskMatch = !isOrdered && itemText.match(/^\[([ xX])\]\s+(.*)$/);
        if (taskMatch) {
          isTaskList = true;
          const label = taskMatch[2];
          const checkKey = state.view + ':' + state.courseId + ':' + slugifyHeading(label).slice(0, 48);
          const isChecked = state.checks.hasOwnProperty(checkKey) ? state.checks[checkKey] : (taskMatch[1].toLowerCase() === 'x');
          itemsHtml += `<li class="task-item ${isChecked ? 'checked' : ''}"><input type="checkbox" ${isChecked ? 'checked' : ''} onchange="toggleTaskCheck('${checkKey}', this)" /><span>${renderInline(label)}</span></li>`;
        } else if (itemText.includes('\n<')) {
          const parts = itemText.split('\n');
          const textPart = parts[0];
          const subPart = parts.slice(1).join('\n');
          itemsHtml += `<li>${renderInline(textPart)}${subPart}</li>`;
        } else {
          itemsHtml += `<li>${renderInline(itemText)}</li>`;
        }
      }
      const cls = isTaskList ? ' class="task-list"' : '';
      return { html: `<${tag}${cls}>${itemsHtml}</${tag}>`, nextIndex: i };
    }

    function copyCode(id, btn) {
      const el = document.getElementById(id);
      if (!el) return;
      navigator.clipboard.writeText(el.textContent).then(() => {
        btn.textContent = 'Copied!';
        setTimeout(() => { btn.textContent = 'Copy'; }, 1400);
      });
    }

    /* === NAVIGATION & LESSON SPLITTING === */
    function splitMarkdownByH1(mdText) {
      const lines = mdText.replace(/\r\n/g, '\n').split('\n');
      const sections = [];
      let currentTitle = 'Giới thiệu';
      let currentLines = [];
      let inFence = false;
      let fenceChar = '';

      for (const line of lines) {
        const fence = line.match(/^\s*(`{3,}|~{3,})/);
        if (fence) {
          if (!inFence) { inFence = true; fenceChar = fence[1][0]; }
          else if (fence[1][0] === fenceChar) inFence = false;
        }
        if (!inFence && /^#\s+/.test(line)) {
          if (currentLines.length > 0 && currentLines.some(l => l.trim() !== '')) {
            sections.push({ title: currentTitle, md: currentLines.join('\n') });
          }
          currentTitle = line.replace(/^#\s+/, '').trim();
          currentLines = [line];
        } else {
          currentLines.push(line);
        }
      }
      if (currentLines.length > 0 && currentLines.some(l => l.trim() !== '')) {
        sections.push({ title: currentTitle, md: currentLines.join('\n') });
      }
      return sections;
    }

    function goView(view, courseId = null, targetSlug = null) {
      state.view = view;
      if (courseId) state.courseId = courseId;

      document.getElementById('tab-map').classList.toggle('active', view === 'map');
      document.getElementById('tab-notes').classList.toggle('active', view === 'notes');
      document.getElementById('tab-guides').classList.toggle('active', view === 'guides');
      document.getElementById('m-tab-map').classList.toggle('active', view === 'map');
      document.getElementById('m-tab-notes').classList.toggle('active', view === 'notes');
      document.getElementById('m-tab-guides').classList.toggle('active', view === 'guides');
      document.getElementById('btn-sidebar').style.display = view === 'map' ? 'none' : 'inline-flex';
      if (window.innerWidth <= 900) state.sidebarOpen = false;
      const bd = document.getElementById('sidebar-backdrop');
      if (bd) bd.classList.remove('open');

      renderApp();

      if (targetSlug) {
        setTimeout(() => jumpAnchor(targetSlug), 60);
      } else {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }

    function openLessonFromMap(courseId, slug, h1Idx) {
      state.courseId = courseId;
      state.view = 'notes';
      if (state.readMode === 'lesson' && typeof h1Idx === 'number') {
        state.lessonIndex = h1Idx;
      }
      goView('notes', courseId, state.readMode === 'full' ? slug : null);
    }

    function jumpAnchor(slug) {
      if (window.innerWidth <= 900) toggleSidebar(false);
      if (state.readMode === 'lesson') {
        const course = COURSES.find(c => c.id === state.courseId);
        const sections = splitMarkdownByH1(course.notes_md);
        const idx = sections.findIndex(s => {
          const m = s.md.match(/^#\s+(.+)$/m);
          return m && slugifyHeading(m[1]) === slug;
        });
        if (idx >= 0) {
          state.lessonIndex = idx;
          renderApp();
          window.scrollTo({ top: 0, behavior: 'smooth' });
          return false;
        }
      }
      const el = document.getElementById(slug);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        return false;
      }
      return false;
    }

    function openMdLink(href) {
      const [filePart, hashPart] = href.split('#');
      const cleanFile = filePart.replace(/^\.\//, '');
      const isGuide = cleanFile.startsWith('study-guides/');
      const match = COURSES.find(c => c.notes_file === cleanFile || c.guide_file === cleanFile);
      if (match) {
        goView(isGuide ? 'guides' : 'notes', match.id, hashPart || null);
      }
      return false;
    }

    function setReadMode(mode) {
      state.readMode = mode;
      state.lessonIndex = 0;
      renderApp();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function stepLesson(delta) {
      const course = COURSES.find(c => c.id === state.courseId);
      const md = state.view === 'guides' ? course.guide_md : course.notes_md;
      const sections = splitMarkdownByH1(md);
      const next = state.lessonIndex + delta;
      if (next >= 0 && next < sections.length) {
        state.lessonIndex = next;
        renderApp();
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }

    /* === RENDER VIEWS === */
    function pairQASections(proseEl) {
      if (!proseEl) return;
      const headings = Array.from(proseEl.querySelectorAll('h2, h3'));
      for (let i = 0; i < headings.length - 1; i++) {
        const qH = headings[i];
        const aH = headings[i + 1];
        if (!/Câu hỏi/i.test(qH.textContent)) continue;
        if (!/Đáp án|Gợi ý đáp án/i.test(aH.textContent)) continue;

        // Collect elements between qH and aH
        const qNodes = [];
        let cur = qH.nextElementSibling;
        while (cur && cur !== aH) {
          qNodes.push(cur);
          cur = cur.nextElementSibling;
        }
        // Collect elements after aH until next heading of same/higher level or HR
        const aNodes = [];
        cur = aH.nextElementSibling;
        while (cur && !/^H[123]$/.test(cur.tagName) && cur.tagName !== 'HR') {
          aNodes.push(cur);
          cur = cur.nextElementSibling;
        }

        // Extract questions (either <ol><li> or <p> starting with Câu X)
        let questions = [];
        if (qNodes.length === 1 && qNodes[0].tagName === 'OL') {
          questions = Array.from(qNodes[0].children).map(li => li.innerHTML);
        } else {
          questions = qNodes
            .filter(n => n.tagName === 'P')
            .map(p => p.innerHTML.replace(/^<strong>Câu\s+\d+\.?<\/strong>\s*/i, ''));
        }

        // Extract answers (<ol><li>)
        let answers = [];
        if (aNodes.length === 1 && aNodes[0].tagName === 'OL') {
          answers = Array.from(aNodes[0].children).map(li => li.innerHTML);
        }

        if (questions.length > 0 && questions.length === answers.length) {
          const listId = 'qa-' + Math.random().toString(36).slice(2, 8);
          const wrap = document.createElement('div');
          wrap.innerHTML = `
            <div class="qa-header-row">
              <div></div>
              <button class="icon-btn" onclick="const el=document.getElementById('${listId}'); el.classList.toggle('hide-answers'); this.textContent = el.classList.contains('hide-answers') ? '👁️ Hiện tất cả đáp án' : '🙈 Ẩn đáp án để tự ôn';">🙈 Ẩn đáp án để tự ôn</button>
            </div>
            <div class="qa-list" id="${listId}">
              ${questions.map((qHtml, idx) => `
                <div class="qa-card">
                  <div class="qa-q">
                    <span class="qa-num">Câu ${idx + 1}</span>
                    <div>${qHtml}</div>
                  </div>
                  <div class="qa-a">
                    <span class="qa-a-label">💡 Đáp án gợi ý</span>
                    <div>${answers[idx]}</div>
                  </div>
                </div>
              `).join('')}
            </div>
          `;
          qH.after(wrap);
          qNodes.forEach(n => n.remove());
          aH.remove();
          aNodes.forEach(n => n.remove());
        }
      }
    }

    function renderApp() {
      const app = document.getElementById('app');
      if (state.view === 'map') {
        app.innerHTML = renderMapView();
      } else {
        app.innerHTML = renderReaderView();
        pairQASections(app.querySelector('.prose'));
      }
    }

    function renderMapView() {
      const totalH1 = COURSES.reduce((acc, c) => acc + c.notes_headings.filter(h => h.level === 1).length, 0);
      return `
        <section class="map-view">
          <div class="map-hero">
            <div>
              <h1>Bản Đồ Học Tập Claude Academy</h1>
              <p>Toàn bộ 100% nội dung gốc từ 8 khóa học chi tiết (<code>*-notes.md</code>) và 8 tài liệu ôn thi (<code>study-guides/</code>) — không cắt bớt, điều hướng tức thì giữa từng bài học.</p>
            </div>
            <div class="stat-pills">
              <div class="stat-pill"><strong>8</strong><span>Khóa học chi tiết</span></div>
              <div class="stat-pill"><strong>136</strong><span>Bài học / chuyên đề</span></div>
              <div class="stat-pill"><strong>8</strong><span>Tài liệu Study Guides</span></div>
            </div>
          </div>

          <h2 class="map-section-title">🗺️ Lộ trình 8 khóa học chi tiết <span class="badge">Đầy đủ 100% nội dung .md</span></h2>
          <div class="course-map-grid">
            ${COURSES.map(c => {
              const h1s = c.notes_headings.filter(h => h.level === 1);
              return `
                <article class="course-node">
                  <div class="course-node-head">
                    <span class="step-badge">Bước ${c.step}</span>
                    <span class="lesson-count-tag">${escapeHtml(c.lessons_label)}</span>
                  </div>
                  <div>
                    <h3>${escapeHtml(c.title)}</h3>
                    <p>${escapeHtml(c.focus)}</p>
                  </div>
                  <div class="lesson-pills" title="Nhấp vào từng bài để nhảy thẳng tới nội dung">
                    ${h1s.map((h, idx) => `
                      <button class="lesson-pill" onclick="openLessonFromMap('${c.id}', '${h.slug}', ${idx})" title="${escapeHtml(h.title)}">
                        ${escapeHtml(h.title)}
                      </button>
                    `).join('')}
                  </div>
                  <div class="course-node-actions">
                    <button class="btn-primary" onclick="goView('notes', '${c.id}')">Đọc toàn bộ bài (${h1s.length} mục)</button>
                    <button class="btn-secondary" onclick="goView('guides', '${c.id}')">📝 Tóm tắt</button>
                  </div>
                </article>
              `;
            }).join('')}
          </div>

          <h2 class="map-section-title">📝 Khu vực Tóm tắt &amp; Ôn thi (study-guides/) <span class="badge">8 tài liệu</span></h2>
          <div class="course-map-grid">
            ${COURSES.map(c => `
              <article class="course-node">
                <div class="course-node-head">
                  <span class="step-badge">Guide ${c.step}</span>
                  <span class="lesson-count-tag">${escapeHtml(c.guide_file)}</span>
                </div>
                <div>
                  <h3>Tóm tắt: ${escapeHtml(c.title)}</h3>
                  <p>${escapeHtml(c.focus)}</p>
                </div>
                <div class="course-node-actions">
                  <button class="btn-primary" onclick="goView('guides', '${c.id}')">Mở Study Guide</button>
                  <button class="btn-secondary" onclick="goView('notes', '${c.id}')">📚 Bài chi tiết</button>
                </div>
              </article>
            `).join('')}
          </div>
        </section>
      `;
    }

    function renderReaderView() {
      const isGuide = state.view === 'guides';
      const course = COURSES.find(c => c.id === state.courseId) || COURSES[0];
      const rawMd = isGuide ? course.guide_md : course.notes_md;
      const headings = isGuide ? course.guide_headings : course.notes_headings;
      const fileLabel = isGuide ? course.guide_file : course.notes_file;

      let contentHtml = '';
      let lessonFooterHtml = '';

      if (state.readMode === 'raw') {
        contentHtml = `<pre class="raw-md-box">${escapeHtml(rawMd)}</pre>`;
      } else if (state.readMode === 'lesson' && !isGuide) {
        const sections = splitMarkdownByH1(rawMd);
        const idx = Math.min(Math.max(0, state.lessonIndex), sections.length - 1);
        const current = sections[idx];
        contentHtml = `<article class="prose">${renderMarkdown(current.md)}</article>`;
        lessonFooterHtml = `
          <div class="lesson-nav-bar">
            <button class="nav-jump-btn" onclick="stepLesson(-1)" ${idx === 0 ? 'disabled' : ''}>
              ← <span>${idx > 0 ? escapeHtml(sections[idx - 1].title) : 'Đầu khóa học'}</span>
            </button>
            <span style="font-family:var(--font-mono);font-size:12px;color:var(--text-muted)">${idx + 1} / ${sections.length}</span>
            <button class="nav-jump-btn" onclick="stepLesson(1)" ${idx === sections.length - 1 ? 'disabled' : ''}>
              <span>${idx < sections.length - 1 ? escapeHtml(sections[idx + 1].title) : 'Cuối khóa học'}</span> →
            </button>
          </div>
        `;
      } else {
        contentHtml = `<article class="prose">${renderMarkdown(rawMd)}</article>`;
        const curIdx = COURSES.findIndex(c => c.id === course.id);
        const prevC = curIdx > 0 ? COURSES[curIdx - 1] : null;
        const nextC = curIdx < COURSES.length - 1 ? COURSES[curIdx + 1] : null;
        lessonFooterHtml = `
          <div class="lesson-nav-bar">
            <button class="nav-jump-btn" ${prevC ? `onclick="goView('${state.view}', '${prevC.id}')"` : 'disabled'}>
              ← <span>${prevC ? escapeHtml(prevC.title) : 'Khóa đầu tiên'}</span>
            </button>
            <button class="btn-secondary" onclick="goView('map')">🗺️ Về Bản đồ</button>
            <button class="nav-jump-btn" ${nextC ? `onclick="goView('${state.view}', '${nextC.id}')"` : 'disabled'}>
              <span>${nextC ? escapeHtml(nextC.title) : 'Khóa cuối cùng'}</span> →
            </button>
          </div>
        `;
      }

      const sidebarHtml = `
        <aside class="sidebar ${state.sidebarOpen ? '' : 'collapsed'}" id="sidebar">
          <div class="sidebar-section-label">${isGuide ? '📝 Study Guides (Tóm tắt)' : '📚 8 Khóa Học Chi Tiết'}</div>
          ${COURSES.map(c => {
            const active = c.id === course.id;
            const cHeadings = (isGuide ? c.guide_headings : c.notes_headings).filter(h => h.level <= 2);
            return `
              <div class="sidebar-course">
                <button class="sidebar-course-btn ${active ? 'active' : ''}" onclick="goView('${state.view}', '${c.id}')">
                  <span class="sidebar-step">${c.step}</span>
                  <span>${escapeHtml(c.title)}</span>
                </button>
                ${active ? `
                  <div class="sidebar-toc">
                    ${cHeadings.map(h => `
                      <button class="toc-item level-${h.level}" onclick="jumpAnchor('${h.slug}')">
                        ${escapeHtml(h.title)}
                      </button>
                    `).join('')}
                  </div>
                ` : ''}
              </div>
            `;
          }).join('')}
        </aside>
      `;

      return `
        <div class="reader-layout">
          ${sidebarHtml}
          <div class="reader-main">
            <div class="reader-toolbar">
              <div class="reader-breadcrumb">
                <button class="icon-btn" onclick="goView('map')">🗺️ Map</button>
                <span>/</span>
                <strong>${escapeHtml(course.title)}</strong>
                <span style="font-family:var(--font-mono);font-size:11.5px;color:var(--text-muted)">(${escapeHtml(fileLabel)})</span>
              </div>
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                <div class="mode-switch" title="Cỡ chữ đọc">
                  <button class="mode-btn" onclick="changeFontSize(-1)">A-</button>
                  <button class="mode-btn" onclick="changeFontSize(1)">A+</button>
                </div>
                <button class="icon-btn" onclick="goView('${isGuide ? 'notes' : 'guides'}', '${course.id}')">
                  ${isGuide ? '📚 Xem bài chi tiết' : '📝 Xem Study Guide'}
                </button>
                <div class="mode-switch">
                  <button class="mode-btn ${state.readMode === 'full' ? 'active' : ''}" onclick="setReadMode('full')">Toàn bộ</button>
                  ${!isGuide ? `<button class="mode-btn ${state.readMode === 'lesson' ? 'active' : ''}" onclick="setReadMode('lesson')">Từng bài</button>` : ''}
                  <button class="mode-btn ${state.readMode === 'raw' ? 'active' : ''}" onclick="setReadMode('raw')">Raw .md</button>
                </div>
              </div>
            </div>
            ${contentHtml}
            ${lessonFooterHtml}
          </div>
        </div>
      `;
    }

    /* === SEARCH === */
    function openSearch() {
      document.getElementById('search-modal').classList.add('open');
      const inp = document.getElementById('search-input');
      inp.focus();
      inp.select();
      runSearch(inp.value);
    }
    function closeSearch() {
      document.getElementById('search-modal').classList.remove('open');
    }
    function runSearch(query) {
      const box = document.getElementById('search-results');
      const q = query.trim().toLowerCase();
      if (!q) {
        box.innerHTML = `<div style="padding:18px;text-align:center;color:var(--text-muted);font-size:13.5px">Nhập từ khóa để tìm trong cả 8 khóa học chi tiết &amp; 8 Study Guides...</div>`;
        return;
      }
      const hits = [];
      for (const c of COURSES) {
        for (const [kind, headings, md] of [
          ['notes', c.notes_headings, c.notes_md],
          ['guides', c.guide_headings, c.guide_md]
        ]) {
          for (const h of headings) {
            if (h.title.toLowerCase().includes(q)) {
              hits.push({
                kind, courseId: c.id, courseTitle: c.title,
                title: h.title, slug: h.slug,
                snippet: kind === 'guides' ? 'Study Guide (Tóm tắt)' : 'Bài học chi tiết'
              });
            }
          }
          if (hits.length < 30) {
            const idx = md.toLowerCase().indexOf(q);
            if (idx !== -1) {
              const start = Math.max(0, idx - 45);
              const snip = md.slice(start, idx + 90).replace(/\s+/g, ' ');
              hits.push({
                kind, courseId: c.id, courseTitle: c.title,
                title: `Khớp nội dung trong ${c.title}`,
                slug: null,
                snippet: '...' + snip + '...'
              });
            }
          }
        }
      }
      const top = hits.slice(0, 35);
      if (top.length === 0) {
        box.innerHTML = `<div style="padding:18px;text-align:center;color:var(--text-muted)">Không tìm thấy kết quả cho "${escapeHtml(query)}"</div>`;
        return;
      }
      box.innerHTML = top.map(h => `
        <button class="search-hit" onclick="closeSearch(); goView('${h.kind}', '${h.courseId}', ${h.slug ? `'${h.slug}'` : 'null'})">
          <div class="search-hit-meta">${h.kind === 'guides' ? '📝 STUDY GUIDE' : '📚 CHI TIẾT'} · ${escapeHtml(h.courseTitle)}</div>
          <div class="search-hit-title">${escapeHtml(h.title)}</div>
          <div class="search-hit-snippet">${escapeHtml(h.snippet)}</div>
        </button>
      `).join('');
    }

    /* === KEYBOARD SHORTCUTS (frontend-slides spirit) === */
    document.addEventListener('keydown', (e) => {
      const tag = (e.target.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea') {
        if (e.key === 'Escape') closeSearch();
        return;
      }
      if (e.key === '/') { e.preventDefault(); openSearch(); }
      else if (e.key.toLowerCase() === 'm') { goView('map'); }
      else if (e.key.toLowerCase() === 'g') { goView('guides'); }
      else if (e.key.toLowerCase() === 'n') { goView('notes'); }
      else if (e.key.toLowerCase() === 't') { toggleTheme(); }
      else if (e.key === 'ArrowRight' && state.readMode === 'lesson' && state.view === 'notes') { stepLesson(1); }
      else if (e.key === 'ArrowLeft' && state.readMode === 'lesson' && state.view === 'notes') { stepLesson(-1); }
    });

    /* === MOBILE TOUCH SWIPE IN LESSON MODE === */
    let touchStartX = 0, touchStartY = 0;
    document.addEventListener('touchstart', (e) => {
      if (e.touches.length !== 1) return;
      touchStartX = e.touches[0].clientX;
      touchStartY = e.touches[0].clientY;
    }, { passive: true });
    document.addEventListener('touchend', (e) => {
      if (state.readMode !== 'lesson' || state.view !== 'notes') return;
      if (e.changedTouches.length !== 1) return;
      const dx = e.changedTouches[0].clientX - touchStartX;
      const dy = e.changedTouches[0].clientY - touchStartY;
      if (Math.abs(dx) > 70 && Math.abs(dy) < 45) {
        if (dx < 0) stepLesson(1);
        else stepLesson(-1);
      }
    }, { passive: true });

    // Initial render
    renderApp();
  </script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
