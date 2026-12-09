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
<html lang="vi" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Claude Academy — Toàn Bộ Tài Liệu &amp; Bản Đồ Học Tập</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23D14309'/%3E%3Cpath fill='none' stroke='%23fff' stroke-width='2.6' stroke-linecap='round' d='M20.5 11.5a6.5 6.5 0 1 0 0 9'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    /* === SWIFT ATLAS UNIFIED DESIGN SYSTEM (Light-First + Dark Mode) === */
    :root {
      --bg-base: #F6F8FA;
      --bg-surface: #FFFFFF;
      --bg-elevated: #EDF1F5;
      --bg-hover: #E5EBF1;
      --bg-code: #141920;
      --bg-code-head: #1C232D;

      --border-subtle: #E2E8F0;
      --border-default: #CBD5E1;
      --border-strong: #94A3B8;

      --text-primary: #111827;
      --text-secondary: #434E5E;
      --text-muted: #5F6C7D;
      --text-inverse: #FFFFFF;

      --accent: #D14309;
      --accent-hover: #B23706;
      --accent-soft: #FFF1EB;
      --accent-border: #FBC8B3;
      --accent-ink: #B23706;

      --accent-gold: #A16207;
      --accent-green: #0F766E;
      --accent-green-soft: #ECFDFA;
      --accent-green-border: #99F6E4;
      --accent-info-soft: #EFF6FF;
      --accent-info-ink: #1E40AF;
      --accent-info-border: #BFDBFE;

      --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05), 0 0 0 1px rgba(15, 23, 42, 0.04);
      --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.07), 0 1px 3px rgba(15, 23, 42, 0.05);
      --shadow-lg: 0 14px 34px rgba(15, 23, 42, 0.12), 0 4px 10px rgba(15, 23, 42, 0.06);

      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 14px;
      --radius-xl: 18px;

      --font-display: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --font-body: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --font-mono: 'JetBrains Mono', 'SF Mono', ui-monospace, Consolas, monospace;
      --ease-ui: cubic-bezier(0.2, 0, 0, 1);
      --sidebar-w: 312px;
      --topbar-h: 58px;
    }

    html[data-theme="dark"] {
      --bg-base: #0D1117;
      --bg-surface: #151B23;
      --bg-elevated: #1E2631;
      --bg-hover: #283241;
      --bg-code: #0A0E14;
      --bg-code-head: #121821;

      --border-subtle: #252E3B;
      --border-default: #334052;
      --border-strong: #4B5B73;

      --text-primary: #F0F6FC;
      --text-secondary: #B4C0CE;
      --text-muted: #8B97A8;
      --text-inverse: #FFFFFF;

      --accent: #C9410C;
      --accent-hover: #E04F16;
      --accent-soft: #2D1810;
      --accent-border: #6B2A12;
      --accent-ink: #FF8757;

      --accent-gold: #FCD34D;
      --accent-green: #5EEAD4;
      --accent-green-soft: #0F2927;
      --accent-green-border: #1A4D48;
      --accent-info-soft: #112142;
      --accent-info-ink: #93C5FD;
      --accent-info-border: #1E3A73;

      --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.35), 0 0 0 1px rgba(255, 255, 255, 0.05);
      --shadow-md: 0 6px 16px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(255, 255, 255, 0.06);
      --shadow-lg: 0 18px 40px rgba(0, 0, 0, 0.55), 0 0 0 1px rgba(255, 255, 255, 0.08);
    }

    .no-transitions *,
    .no-transitions *::before,
    .no-transitions *::after {
      transition: none !important;
    }

    *, *::before, *::after { box-sizing: border-box; }
    html {
      font-size: 16px;
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
      scroll-behavior: smooth;
    }
    body {
      margin: 0;
      background: var(--bg-base);
      color: var(--text-primary);
      font-family: var(--font-body);
      font-size: 15.5px;
      line-height: 1.6;
      overflow-x: hidden;
    }
    button, input { font-family: inherit; color: inherit; }
    button { cursor: pointer; -webkit-tap-highlight-color: transparent; }
    :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
    .tabular { font-variant-numeric: tabular-nums; }

    /* === TOPBAR (Matches Swift Atlas) === */
    .topbar {
      position: fixed;
      top: 0; left: 0; right: 0;
      height: var(--topbar-h);
      background: var(--bg-surface);
      border-bottom: 1px solid var(--border-subtle);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 20px;
      gap: 16px;
      z-index: 50;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      user-select: none;
      min-width: 0;
      background: none;
      border: none;
      padding: 4px 0;
      color: var(--text-primary);
      font-weight: 700;
      font-size: 1rem;
      letter-spacing: -0.02em;
    }
    .brand-mark {
      width: 30px; height: 30px;
      border-radius: 8px;
      background: var(--accent);
      display: grid;
      place-items: center;
      color: #FFFFFF;
      flex-shrink: 0;
    }
    .brand-text {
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
    }
    .nav-tab {
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-secondary);
      font-size: 0.875rem;
      font-weight: 600;
      padding: 6px 13px;
      border-radius: 7px;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      transition: background-color 140ms var(--ease-ui), color 140ms var(--ease-ui);
      white-space: nowrap;
    }
    @media (hover: hover) {
      .nav-tab:hover { color: var(--text-primary); background: var(--bg-hover); }
    }
    .nav-tab.active {
      background: var(--bg-surface);
      color: var(--text-primary);
      border-color: var(--border-subtle);
      box-shadow: var(--shadow-sm);
    }
    .nav-tab svg { width: 16px; height: 16px; flex-shrink: 0; }

    .topbar-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }
    .ext-course-link {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      height: 36px;
      padding: 0 12px;
      border-radius: var(--radius-md);
      border: 1px solid var(--accent-border);
      background: var(--accent-soft);
      color: var(--accent-ink);
      font-size: 0.82rem;
      font-weight: 700;
      text-decoration: none;
      white-space: nowrap;
      transition: border-color 140ms var(--ease-ui);
    }
    @media (hover: hover) {
      .ext-course-link:hover { border-color: var(--accent); }
    }

    .search-trigger {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      height: 36px;
      padding: 0 12px;
      border-radius: var(--radius-md);
      border: 1px solid var(--border-default);
      background: var(--bg-base);
      color: var(--text-muted);
      font-size: 0.85rem;
      transition: border-color 140ms var(--ease-ui), color 140ms var(--ease-ui);
    }
    @media (hover: hover) {
      .search-trigger:hover { border-color: var(--border-strong); color: var(--text-primary); }
    }

    .icon-btn {
      border: 1px solid var(--border-subtle);
      background: var(--bg-surface);
      color: var(--text-secondary);
      border-radius: var(--radius-md);
      height: 36px;
      padding: 0 11px;
      font-size: 0.84rem;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: background-color 140ms var(--ease-ui), color 140ms var(--ease-ui), border-color 140ms var(--ease-ui), transform 150ms ease-out;
      white-space: nowrap;
    }
    .icon-btn.square { width: 36px; padding: 0; }
    @media (hover: hover) {
      .icon-btn:hover { color: var(--text-primary); border-color: var(--border-default); background: var(--bg-elevated); }
    }
    .icon-btn.active {
      border-color: var(--accent-border);
      color: var(--accent-ink);
      background: var(--accent-soft);
    }
    @media (prefers-reduced-motion: no-preference) {
      .icon-btn:active, .btn-primary:active, .btn-secondary:active { transform: scale(0.96); }
    }
    .kbd {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      padding: 2px 6px;
      border-radius: 5px;
      background: var(--bg-surface);
      border: 1px solid var(--border-default);
      color: var(--text-muted);
    }

    /* === SHELL LAYOUT === */
    .app-shell {
      padding-top: var(--topbar-h);
      min-height: 100vh;
    }

    /* === COURSE MAP / OVERVIEW VIEW === */
    .map-view {
      max-width: 1280px;
      margin: 0 auto;
      padding: 28px 24px 72px;
    }

    .map-hero {
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: end;
      gap: 24px;
      margin-bottom: 24px;
      padding-bottom: 24px;
      border-bottom: 1px solid var(--border-subtle);
    }
    .map-hero h1 {
      font-size: clamp(1.625rem, 2.6vw, 2.125rem);
      font-weight: 800;
      line-height: 1.18;
      margin: 0 0 8px;
      letter-spacing: -0.03em;
    }
    .map-hero p {
      margin: 0;
      color: var(--text-secondary);
      font-size: 0.95rem;
      max-width: 66ch;
    }
    .map-hero code {
      font-family: var(--font-mono);
      font-size: 0.84em;
      padding: 2px 6px;
      border-radius: 5px;
      background: var(--bg-elevated);
      color: var(--accent-ink);
    }

    .stat-strip {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 28px;
    }
    .stat-tile {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      padding: 16px 18px;
    }
    .stat-tile-label {
      font-size: 0.8125rem;
      color: var(--text-muted);
      font-weight: 500;
      margin-bottom: 6px;
    }
    .stat-tile strong {
      display: block;
      font-size: 1.5rem;
      font-weight: 800;
      letter-spacing: -0.02em;
      line-height: 1.15;
      color: var(--text-primary);
    }
    .stat-tile-sub {
      margin-top: 6px;
      font-size: 0.78rem;
      color: var(--text-muted);
    }

    .map-section-title {
      font-size: 1.125rem;
      font-weight: 800;
      letter-spacing: -0.015em;
      margin: 30px 0 14px;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .map-section-title .badge {
      font-size: 0.75rem;
      padding: 3px 9px;
      border-radius: 6px;
      background: var(--accent-soft);
      color: var(--accent-ink);
      border: 1px solid var(--accent-border);
      font-weight: 600;
    }

    .course-map-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 16px;
    }
    .course-node {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-xl);
      padding: 20px 22px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      transition: border-color 140ms var(--ease-ui), box-shadow 140ms var(--ease-ui);
    }
    @media (hover: hover) {
      .course-node:hover {
        border-color: var(--border-strong);
        box-shadow: var(--shadow-md);
      }
    }
    .course-node-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .step-badge {
      font-size: 0.75rem;
      font-weight: 700;
      color: var(--accent-ink);
      background: var(--accent-soft);
      border: 1px solid var(--accent-border);
      padding: 3px 9px;
      border-radius: 6px;
      flex-shrink: 0;
    }
    .lesson-count-tag {
      font-size: 0.78rem;
      color: var(--text-muted);
      font-weight: 500;
    }
    .course-node h3 {
      font-size: 1.075rem;
      font-weight: 800;
      letter-spacing: -0.015em;
      margin: 2px 0 6px;
      line-height: 1.3;
    }
    .course-node p {
      margin: 0;
      font-size: 0.875rem;
      color: var(--text-secondary);
      line-height: 1.52;
    }

    .lesson-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      max-height: 144px;
      overflow-y: auto;
      padding-right: 4px;
    }
    .lesson-pill {
      font-size: 0.76rem;
      font-weight: 500;
      padding: 4px 9px;
      border-radius: 6px;
      background: var(--bg-base);
      border: 1px solid var(--border-subtle);
      color: var(--text-secondary);
      transition: background-color 140ms var(--ease-ui), border-color 140ms var(--ease-ui), color 140ms var(--ease-ui);
      text-align: left;
      max-width: 100%;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    @media (hover: hover) {
      .lesson-pill:hover {
        background: var(--accent-soft);
        border-color: var(--accent-border);
        color: var(--accent-ink);
      }
    }

    .course-node-actions {
      display: flex;
      gap: 8px;
      margin-top: auto;
      padding-top: 12px;
      border-top: 1px solid var(--border-subtle);
    }
    .btn-primary {
      flex: 1;
      height: 36px;
      border: 1px solid transparent;
      background: var(--accent);
      color: var(--text-inverse);
      font-weight: 600;
      font-size: 0.84rem;
      padding: 0 14px;
      border-radius: var(--radius-md);
      transition: background-color 140ms var(--ease-ui), transform 150ms ease-out;
    }
    @media (hover: hover) {
      .btn-primary:hover { background: var(--accent-hover); }
    }
    .btn-secondary {
      height: 36px;
      border: 1px solid var(--border-default);
      background: var(--bg-surface);
      color: var(--text-primary);
      font-weight: 600;
      font-size: 0.84rem;
      padding: 0 14px;
      border-radius: var(--radius-md);
      transition: background-color 140ms var(--ease-ui), border-color 140ms var(--ease-ui), transform 150ms ease-out;
      white-space: nowrap;
    }
    @media (hover: hover) {
      .btn-secondary:hover { background: var(--bg-elevated); border-color: var(--border-strong); }
    }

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
      overscroll-behavior: contain;
      padding: 16px 12px 40px;
      transition: margin-left 220ms var(--ease-ui);
    }
    .sidebar.collapsed {
      margin-left: calc(-1 * var(--sidebar-w));
    }

    .sidebar-section-label {
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--text-muted);
      padding: 6px 10px 8px;
    }

    .sidebar-course { margin-bottom: 4px; }
    .sidebar-course-btn {
      width: 100%;
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-secondary);
      text-align: left;
      padding: 8px 10px;
      border-radius: 9px;
      display: flex;
      align-items: center;
      gap: 9px;
      font-size: 0.85rem;
      font-weight: 600;
      transition: background-color 140ms var(--ease-ui), color 140ms var(--ease-ui);
    }
    @media (hover: hover) {
      .sidebar-course-btn:hover { background: var(--bg-elevated); color: var(--text-primary); }
    }
    .sidebar-course-btn.active {
      background: var(--accent-soft);
      border-color: var(--accent-border);
      color: var(--accent-ink);
    }
    .sidebar-step {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      font-weight: 700;
      width: 24px; height: 24px;
      border-radius: 6px;
      background: var(--bg-elevated);
      color: var(--text-secondary);
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }
    .sidebar-course-btn.active .sidebar-step {
      background: var(--accent);
      color: #FFFFFF;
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
      font-size: 0.8rem;
      padding: 5px 8px;
      border-radius: 6px;
      line-height: 1.38;
      transition: background-color 120ms var(--ease-ui), color 120ms var(--ease-ui);
    }
    @media (hover: hover) {
      .toc-item:hover { color: var(--text-primary); background: var(--bg-elevated); }
    }
    .toc-item.active {
      color: var(--accent-ink);
      background: var(--accent-soft);
      font-weight: 600;
    }
    .toc-item.level-2 { padding-left: 16px; font-size: 0.77rem; }

    /* === MAIN CONTENT AREA === */
    .reader-main {
      flex: 1;
      min-width: 0;
      padding: 24px 36px 96px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .reader-toolbar {
      width: 100%;
      max-width: 900px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 10px 14px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-sm);
      margin-bottom: 24px;
    }
    .reader-breadcrumb {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.85rem;
      color: var(--text-secondary);
      flex-wrap: wrap;
    }
    .reader-breadcrumb strong { color: var(--text-primary); }
    .mode-switch {
      display: flex;
      gap: 3px;
      background: var(--bg-elevated);
      padding: 3px;
      border-radius: 8px;
    }
    .mode-btn {
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-secondary);
      font-size: 0.78rem;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 6px;
    }
    .mode-btn.active {
      background: var(--bg-surface);
      color: var(--text-primary);
      border-color: var(--border-subtle);
      box-shadow: var(--shadow-sm);
    }

    /* === MARKDOWN PROSE (Editorial Documentation Surface) === */
    .prose {
      width: 100%;
      max-width: 900px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-xl);
      padding: 32px 38px 40px;
      font-size: var(--prose-size, 15.5px);
      line-height: 1.75;
    }
    .prose h1, .prose h2, .prose h3, .prose h4 {
      color: var(--text-primary);
      scroll-margin-top: 84px;
      line-height: 1.28;
      letter-spacing: -0.02em;
    }
    .prose h1 {
      font-size: clamp(1.375rem, 2.4vw, 1.75rem);
      font-weight: 800;
      margin: 40px 0 16px;
      padding: 0 0 12px 14px;
      border-bottom: 1px solid var(--border-subtle);
      border-left: 4px solid var(--accent);
    }
    .prose h1:first-child { margin-top: 0; }
    .prose h2 {
      font-size: 1.2rem;
      font-weight: 700;
      margin: 30px 0 10px;
      padding-top: 6px;
      color: var(--accent-ink);
    }
    .prose h3 {
      font-size: 1.05rem;
      font-weight: 700;
      margin: 22px 0 8px;
    }
    .prose p { margin: 0 0 14px; color: var(--text-secondary); }
    .prose strong { color: var(--text-primary); font-weight: 700; }
    .prose a { color: var(--accent-ink); text-decoration: underline; text-underline-offset: 3px; }
    .prose ul, .prose ol { margin: 0 0 16px; padding-left: 22px; color: var(--text-secondary); }
    .prose li { margin-bottom: 7px; }
    .prose li::marker { color: var(--accent); font-weight: 700; }

    .prose ul.task-list { list-style: none; padding-left: 0; }
    .prose li.task-item {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 10px 14px;
      margin-bottom: 8px;
      background: var(--bg-base);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      cursor: pointer;
      transition: border-color 140ms var(--ease-ui), background-color 140ms var(--ease-ui);
    }
    @media (hover: hover) {
      .prose li.task-item:hover { border-color: var(--accent-border); }
    }
    .prose li.task-item input[type="checkbox"] {
      margin-top: 4px;
      width: 17px; height: 17px;
      accent-color: var(--accent);
      flex-shrink: 0;
      cursor: pointer;
    }
    .prose li.task-item.checked { opacity: 0.72; background: var(--bg-elevated); }
    .prose li.task-item.checked span { text-decoration: line-through; }

    /* Collapsible Answer Cards (<details>) */
    .prose details {
      margin: 16px 0 22px;
      background: var(--bg-base);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-lg);
      overflow: hidden;
    }
    .prose details summary {
      padding: 12px 16px;
      font-weight: 700;
      font-size: 0.92rem;
      color: var(--accent-ink);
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
      font-size: 0.74rem;
    }
    .prose details[open] summary::after { content: "Thu gọn ▴"; }
    .prose details .details-body {
      padding: 16px 18px 8px;
      border-top: 1px solid var(--border-subtle);
    }

    .prose blockquote {
      margin: 18px 0;
      padding: 12px 16px;
      border-left: 3.5px solid var(--accent);
      background: var(--bg-base);
      border-radius: 0 var(--radius-md) var(--radius-md) 0;
      color: var(--text-secondary);
      border-top: 1px solid var(--border-subtle);
      border-right: 1px solid var(--border-subtle);
      border-bottom: 1px solid var(--border-subtle);
    }
    .prose blockquote p:last-child { margin-bottom: 0; }
    .prose hr { border: none; border-top: 1px solid var(--border-subtle); margin: 28px 0; }

    /* === PAIRED Q&A CARDS === */
    .qa-header-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin: 24px 0 12px;
    }
    .qa-header-row h2, .qa-header-row h3 { margin: 0 !important; }
    .qa-list { display: flex; flex-direction: column; gap: 12px; margin: 12px 0 26px; }
    .qa-card {
      background: var(--bg-base);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-lg);
      padding: 16px 18px;
    }
    .qa-q {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      font-weight: 700;
      color: var(--text-primary);
      line-height: 1.55;
    }
    .qa-num {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      font-weight: 700;
      color: #FFFFFF;
      background: var(--accent);
      padding: 3px 8px;
      border-radius: 6px;
      flex-shrink: 0;
      margin-top: 2px;
    }
    .qa-a {
      margin-top: 12px;
      padding: 11px 14px;
      background: var(--accent-green-soft);
      border: 1px solid var(--accent-green-border);
      border-radius: var(--radius-md);
      color: var(--text-primary);
      font-size: 0.94em;
      line-height: 1.62;
    }
    .qa-a-label {
      font-size: 0.75rem;
      font-weight: 700;
      color: var(--accent-green);
      display: block;
      margin-bottom: 4px;
    }
    .qa-list.hide-answers .qa-a { display: none; }

    /* Code Blocks (Always High-Contrast Dark like Swift Atlas) */
    .prose code {
      font-family: var(--font-mono);
      font-size: 0.85em;
      background: var(--bg-elevated);
      color: var(--accent-ink);
      padding: 2px 6px;
      border-radius: 5px;
    }
    .code-wrap {
      position: relative;
      margin: 14px 0;
      border-radius: var(--radius-md);
      overflow: hidden;
      border: 1px solid rgba(255, 255, 255, 0.08);
      background: var(--bg-code);
    }
    .code-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 6px 12px;
      background: var(--bg-code-head);
      font-family: var(--font-mono);
      font-size: 0.74rem;
      color: #9BA7B4;
    }
    .copy-code-btn {
      border: 1px solid rgba(255, 255, 255, 0.14);
      background: transparent;
      color: #D0D7DE;
      font-family: var(--font-body);
      font-size: 0.72rem;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 6px;
    }
    .copy-code-btn:hover { background: rgba(255, 255, 255, 0.08); }
    .code-wrap pre {
      margin: 0;
      padding: 14px 16px;
      overflow-x: auto;
      font-family: var(--font-mono);
      font-size: 0.835rem;
      line-height: 1.58;
      color: #E6EDF3;
    }
    .code-wrap pre code {
      background: none;
      color: inherit;
      padding: 0;
      font-size: inherit;
    }

    .table-wrap {
      width: 100%;
      overflow-x: auto;
      margin: 18px 0;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      background: var(--bg-surface);
    }
    .prose table { width: 100%; border-collapse: collapse; font-size: 0.875rem; }
    .prose th, .prose td {
      padding: 11px 14px;
      border-bottom: 1px solid var(--border-subtle);
      text-align: left;
      vertical-align: top;
    }
    .prose th { background: var(--bg-elevated); font-weight: 700; color: var(--text-primary); }
    .prose td { color: var(--text-secondary); }
    .prose tr:last-child td { border-bottom: none; }

    /* Raw Markdown view */
    .raw-md-box {
      width: 100%;
      max-width: 900px;
      background: var(--bg-code);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      padding: 20px;
      font-family: var(--font-mono);
      font-size: 0.82rem;
      line-height: 1.6;
      white-space: pre-wrap;
      word-break: break-word;
      color: #E6EDF3;
    }

    /* Lesson Navigator Footer */
    .lesson-nav-bar {
      width: 100%;
      max-width: 900px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-top: 24px;
    }
    .nav-jump-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 16px;
      border-radius: var(--radius-md);
      border: 1px solid var(--border-default);
      background: var(--bg-surface);
      color: var(--text-primary);
      font-size: 0.85rem;
      font-weight: 600;
      transition: background-color 140ms var(--ease-ui), border-color 140ms var(--ease-ui);
      max-width: 48%;
    }
    @media (hover: hover) {
      .nav-jump-btn:hover:not(:disabled) { border-color: var(--accent-border); background: var(--accent-soft); color: var(--accent-ink); }
    }
    .nav-jump-btn:disabled { opacity: 0.4; cursor: not-allowed; }
    .nav-jump-btn span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

    /* === SEARCH MODAL (Matches Swift Atlas) === */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(9, 13, 20, 0.56);
      backdrop-filter: blur(3px);
      display: none;
      align-items: flex-start;
      justify-content: center;
      padding: 72px 16px 24px;
      z-index: 100;
    }
    .modal-backdrop.open { display: flex; }
    .search-modal {
      width: min(640px, 100%);
      background: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-xl);
      box-shadow: var(--shadow-lg);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      max-height: 75vh;
    }
    .search-input-row {
      display: flex;
      align-items: center;
      padding: 14px 18px;
      border-bottom: 1px solid var(--border-subtle);
      gap: 10px;
    }
    .search-input-row input {
      flex: 1;
      border: none;
      background: transparent;
      color: var(--text-primary);
      font-size: 0.975rem;
      outline: none;
    }
    .search-results {
      overflow-y: auto;
      overscroll-behavior: contain;
      padding: 8px;
    }
    .search-hit {
      width: 100%;
      border: none;
      background: transparent;
      text-align: left;
      padding: 10px 12px;
      border-radius: 8px;
      display: block;
      color: var(--text-primary);
    }
    @media (hover: hover) {
      .search-hit:hover { background: var(--bg-elevated); }
    }
    .search-hit-meta {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      font-weight: 600;
      color: var(--accent-ink);
      margin-bottom: 2px;
    }
    .search-hit-title { font-weight: 700; font-size: 0.88rem; margin-bottom: 2px; }
    .search-hit-snippet {
      font-size: 0.78rem;
      color: var(--text-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    /* === GLOSSARY VIEW (Matches Swift Atlas) === */
    .glossary-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 20px;
    }
    .glossary-search {
      height: 38px;
      min-width: 260px;
      flex: 1;
      max-width: 420px;
      padding: 0 14px;
      border-radius: var(--radius-md);
      border: 1px solid var(--border-default);
      background: var(--bg-surface);
      color: var(--text-primary);
      font-size: 0.875rem;
    }
    .pill-group {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }
    .filter-pill {
      height: 32px;
      padding: 0 12px;
      border-radius: 999px;
      border: 1px solid var(--border-subtle);
      background: var(--bg-surface);
      color: var(--text-secondary);
      font-size: 0.8125rem;
      font-weight: 600;
      transition: background-color 140ms var(--ease-ui), border-color 140ms var(--ease-ui), color 140ms var(--ease-ui);
    }
    @media (hover: hover) {
      .filter-pill:hover { border-color: var(--border-strong); color: var(--text-primary); }
    }
    .filter-pill[aria-pressed="true"] {
      background: var(--accent-soft);
      color: var(--accent-ink);
      border-color: var(--accent-border);
    }
    .glossary-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(min(360px, 100%), 1fr));
      gap: 18px;
    }
    .glossary-card {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-xl);
      padding: 20px 22px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      min-width: 0;
      max-width: 100%;
      overflow-wrap: anywhere;
    }
    .glossary-card-head {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 10px;
      min-width: 0;
    }
    .glossary-term {
      margin: 0;
      font-size: 1.05rem;
      font-weight: 800;
      font-family: var(--font-mono);
      color: var(--accent-ink);
      letter-spacing: -0.015em;
      min-width: 0;
      overflow-wrap: anywhere;
    }
    .glossary-cat {
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 6px;
      font-size: 0.72rem;
      font-weight: 600;
      border: 1px solid var(--border-subtle);
      background: var(--bg-elevated);
      color: var(--text-secondary);
      white-space: nowrap;
      flex-shrink: 0;
    }
    .glossary-question {
      margin: 0;
      font-size: 0.9375rem;
      font-weight: 700;
      color: var(--text-primary);
      line-height: 1.4;
    }
    .glossary-body {
      margin: 0;
      font-size: 0.875rem;
      color: var(--text-secondary);
      line-height: 1.6;
    }
    .glossary-body code, .glossary-myth code {
      font-family: var(--font-mono);
      font-size: 0.84em;
      padding: 1px 5px;
      border-radius: 4px;
      background: var(--bg-elevated);
      color: var(--accent-ink);
    }
    .glossary-myth {
      padding: 10px 13px;
      border-radius: var(--radius-md);
      background: var(--accent-info-soft);
      border: 1px solid var(--accent-info-border);
      color: var(--accent-info-ink);
      font-size: 0.825rem;
      line-height: 1.55;
    }
    .glossary-code {
      margin: 0;
      padding: 12px 14px;
      border-radius: var(--radius-md);
      background: var(--bg-code);
      color: #E6EDF3;
      font-family: var(--font-mono);
      font-size: 0.79rem;
      line-height: 1.55;
      overflow-x: auto;
      white-space: pre;
      max-width: 100%;
      min-width: 0;
    }

    /* === MOBILE BACKDROP & BOTTOM BAR === */
    .sidebar-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(9, 13, 20, 0.5);
      z-index: 35;
    }
    .sidebar-backdrop.open { display: block; }

    .mobile-bottom-nav {
      display: none;
      position: fixed;
      bottom: 0; left: 0; right: 0;
      background: var(--bg-surface);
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
      font-size: 0.72rem;
      font-weight: 600;
      padding: 6px 4px;
      border-radius: 8px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 3px;
    }
    .mobile-nav-btn svg { width: 18px; height: 18px; }
    .mobile-nav-btn.active { color: var(--accent-ink); background: var(--accent-soft); }

    @media (max-width: 1080px) {
      .stat-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .search-trigger .search-label, .search-trigger .kbd { display: none; }
    }

    @media (max-width: 900px) {
      .topbar { padding: 0 14px; gap: 10px; }
      .nav-tabs { display: none; }
      .kbd { display: none; }
      .mobile-bottom-nav { display: flex; }
      .app-shell { padding-bottom: 72px; }
      .map-hero { grid-template-columns: 1fr; gap: 14px; }
      .sidebar {
        position: fixed;
        left: 0;
        top: var(--topbar-h);
        bottom: 58px;
        height: auto;
        width: min(84vw, 312px);
        z-index: 40;
        box-shadow: var(--shadow-lg);
      }
      .sidebar.collapsed { margin-left: calc(-1 * min(84vw, 312px)); }
      .reader-main { padding: 16px 14px 90px; }
      .prose { padding: 20px 18px 28px; border-radius: var(--radius-lg); overflow-wrap: anywhere; }
      .map-view { padding: 20px 14px 90px; }
      .course-map-grid, .glossary-grid { grid-template-columns: 1fr; gap: 14px; }
      .glossary-search { min-width: 0; max-width: none; width: 100%; }
      .course-node { padding: 16px; }
      .lesson-nav-bar { flex-wrap: wrap; gap: 8px; }
      .nav-jump-btn { max-width: 100%; flex: 1 1 44%; padding: 10px 12px; font-size: 0.82rem; }
      .hide-sm { display: none; }
    }

    @media (max-width: 480px) {
      .stat-strip { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <button type="button" class="brand" onclick="goView('map')" title="Về Tổng quan khóa học (M)">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M16.5 7.5a6 6 0 1 0 0 9"/></svg>
      </span>
      <span class="brand-text">Claude Academy</span>
    </button>

    <nav class="nav-tabs" role="tablist" aria-label="Điều hướng chính">
      <button type="button" class="nav-tab active" id="tab-map" onclick="goView('map')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
        <span>Tổng quan</span>
      </button>
      <button type="button" class="nav-tab" id="tab-notes" onclick="goView('notes')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/></svg>
        <span>Bài học chi tiết</span>
      </button>
      <button type="button" class="nav-tab" id="tab-guides" onclick="goView('guides')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
        <span>Study Guides</span>
      </button>
      <button type="button" class="nav-tab" id="tab-glossary" onclick="goView('glossary')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>
        <span>Từ điển từ khóa</span>
      </button>
    </nav>

    <div class="topbar-actions">
      <button type="button" class="icon-btn" id="btn-sidebar" onclick="toggleSidebar()" title="Ẩn/hiện mục lục bên trái" style="display:none">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
        <span class="hide-sm">Mục lục</span>
      </button>
      <a href="https://mluan204.github.io/swift-knowledge/" target="_blank" rel="noopener noreferrer" class="ext-course-link" aria-label="Mở Swift Atlas trong tab mới">
        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>
        <span>Swift Course</span>
      </a>
      <button type="button" class="search-trigger" onclick="openSearch()" title="Tìm kiếm toàn bộ nội dung (Ctrl+K hoặc /)">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
        <span class="search-label">Tìm nhanh...</span>
        <span class="kbd">Ctrl K</span>
      </button>
      <button type="button" class="icon-btn square" id="btn-theme" onclick="toggleTheme()" aria-label="Đổi giao diện Sáng / Tối"></button>
    </div>
  </header>

  <main class="app-shell" id="app"></main>
  <div class="sidebar-backdrop" id="sidebar-backdrop" onclick="toggleSidebar(false)"></div>

  <nav class="mobile-bottom-nav" aria-label="Điều hướng di động">
    <button type="button" class="mobile-nav-btn active" id="m-tab-map" onclick="goView('map')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
      <span>Tổng quan</span>
    </button>
    <button type="button" class="mobile-nav-btn" id="m-tab-notes" onclick="goView('notes')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/></svg>
      <span>Bài học</span>
    </button>
    <button type="button" class="mobile-nav-btn" id="m-tab-guides" onclick="goView('guides')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
      <span>Tóm tắt</span>
    </button>
    <button type="button" class="mobile-nav-btn" id="m-tab-glossary" onclick="goView('glossary')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>
      <span>Từ điển</span>
    </button>
    <button type="button" class="mobile-nav-btn" id="m-btn-toc" onclick="if(state.view==='map'||state.view==='glossary'){goView('notes');}else{toggleSidebar();}">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
      <span>Mục lục</span>
    </button>
  </nav>

  <div class="modal-backdrop" id="search-modal" onclick="if(event.target===this) closeSearch()">
    <div class="search-modal">
      <div class="search-input-row">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--text-muted);flex-shrink:0;"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
        <input id="search-input" type="search" placeholder="Tìm bài học, khái niệm, lệnh, API, study guide..." oninput="runSearch(this.value)" autocomplete="off" />
        <span class="kbd">ESC</span>
      </div>
      <div class="search-results" id="search-results"></div>
    </div>
  </div>

  <script id="course-data" type="application/json">__COURSE_DATA_JSON__</script>
  <script>
    /* === DATA & STATE === */
    const COURSES = JSON.parse(document.getElementById('course-data').textContent);

    const GLOSSARY = [
      // 1. LLM Core
      {
        id: 'kw-next-token', term: 'Next Token Prediction', category: 'LLM Core', courseId: 'ai-capabilities-and-limitations',
        question: 'Bản chất LLM tạo ra câu trả lời bằng cách nào?',
        whatIsIt: 'LLM không tra cứu cơ sở dữ liệu sự thật mà dự đoán **token tiếp theo có xác suất hợp lý nhất** dựa trên toàn bộ ngữ cảnh đứng trước nó, lặp lại liên tục cho đến khi kết thúc câu trả lời.',
        misconception: 'LLM có thể viết cực kỳ trôi chảy và tự tin nhưng vẫn sai sự thật — vì mục tiêu tối ưu lõi là sự hợp lý về ngôn ngữ, không phải kiểm chứng chân lý tuyệt đối.',
        code: 'Input: "Thủ đô của Việt Nam là"\nModel phân bố xác suất -> chọn token " Hà" -> " Nội"'
      },
      {
        id: 'kw-context-window', term: 'Token & Context Window', category: 'LLM Core', courseId: 'ai-capabilities-and-limitations',
        question: 'Context Window khác gì bộ nhớ dài hạn (Training Data)?',
        whatIsIt: '**Token** là đơn vị mảnh từ (~0.75 từ tiếng Anh). **Context Window** là **Working Memory (RAM tạm thời)** chứa toàn bộ system prompt, lịch sử hội thoại, file đính kèm và kết quả tool trong phiên hiện tại.',
        misconception: 'Context Window lớn (200K–1M tokens) không có nghĩa là cứ nhồi thật nhiều rác vào sẽ tốt hơn — ngữ cảnh quá loãng gây suy giảm độ chính xác ("lost in the middle") và tăng chi phí.',
        code: 'Context Window = System Prompt + Tools + History + Current Turn'
      },
      {
        id: 'kw-hallucination', term: 'Hallucination (Ảo giác)', category: 'LLM Core', courseId: 'ai-capabilities-and-limitations',
        question: 'Tại sao Claude đôi khi bịa ra API hoặc trích dẫn không có thật?',
        whatIsIt: 'Khi thiếu dữ kiện trong ngữ cảnh hoặc vượt quá kiến thức huấn luyện, mô hình vẫn cố hoàn thành mẫu câu hợp lý nhất -> sinh ra thông tin sai lệch nhưng nghe rất thuyết phục.',
        misconception: 'Giảm ảo giác hiệu quả nhất không phải là "mắng" AI mà là **cung cấp nguồn tài liệu thật (RAG / Tool)**, cho phép mô hình nói *"Tôi không biết"*, và yêu cầu trích dẫn trực tiếp.',
        code: '<rules>Chỉ trả lời dựa trên <docs>. Nếu không có, hãy nói rõ là không đủ thông tin.</rules>'
      },
      {
        id: 'kw-steerability', term: 'Steerability & System Prompt', category: 'LLM Core', courseId: 'ai-capabilities-and-limitations',
        question: 'System Prompt khác gì User Prompt?',
        whatIsIt: '**System Prompt** thiết lập vai trò, quy tắc bất biến, giọng điệu và định dạng đầu ra xuyên suốt phiên. **Steerability** là mức độ mô hình tuân thủ chặt chẽ các chỉ dẫn đó.',
        misconception: 'Đặt luật cứng trong System Prompt rõ ràng, có cấu trúc (dùng thẻ XML) sẽ ổn định hơn rất nhiều so với nhắc đi nhắc lại trong từng tin nhắn User.',
        code: 'system: "Bạn là kỹ sư review code. Luôn chỉ rõ file, dòng và mức độ nghiêm trọng."'
      },

      // 2. Prompting & 4D Fluency
      {
        id: 'kw-4d', term: '4D AI Fluency Framework', category: 'Prompting & 4D', courseId: 'ai-fluency-framework-foundations',
        question: '4 chữ D trong AI Fluency gồm những năng lực nào?',
        whatIsIt: '1. **Delegation** (chọn đúng việc nên giao AI vs người làm)\n2. **Description** (mô tả mục tiêu, ngữ cảnh, ràng buộc rõ ràng)\n3. **Discernment** (đánh giá phản biện, phát hiện lỗi/thiên kiến)\n4. **Diligence** (chịu trách nhiệm, kiểm chứng, bảo mật dữ liệu).',
        misconception: 'AI Fluency không chỉ là "viết prompt hay" (Description) — thiếu Discernment và Diligence sẽ dẫn đến ship bug hoặc rò rỉ dữ liệu.',
        code: 'Delegation -> Description -> Discernment -> Diligence'
      },
      {
        id: 'kw-few-shot', term: 'Few-Shot Prompting', category: 'Prompting & 4D', courseId: 'ai-fluency-framework-foundations',
        question: 'Khi nào cần dùng Few-Shot thay vì Zero-Shot?',
        whatIsIt: 'Thay vì chỉ giải thích bằng lời (Zero-Shot), bạn đưa **2–5 cặp ví dụ Input → Output chuẩn** để mô hình bắt chước chính xác cấu trúc, phong cách và xử lý edge-case.',
        misconception: 'Ví dụ phải đa dạng và đúng định dạng thật; đưa ví dụ cẩu thả sẽ làm mô hình học theo chính lỗi sai đó.',
        code: '<examples>\n  <ex><in>Lỗi 401</in><out>{"severity":"high","action":"reauth"}</out></ex>\n</examples>'
      },
      {
        id: 'kw-cot-thinking', term: 'Chain of Thought & Extended Thinking', category: 'Prompting & 4D', courseId: 'building-with-the-claude-api',
        question: 'Cho Claude "suy nghĩ trước khi trả lời" giúp ích gì?',
        whatIsIt: 'Yêu cầu phân tích từng bước (Chain of Thought) hoặc bật **Extended Thinking** cho phép mô hình phân bổ thêm token suy luận cho bài toán khó (debug, kiến trúc, toán học) trước khi chốt kết quả cuối.',
        misconception: 'Không cần bật Thinking budget lớn cho tác vụ phân loại đơn giản — hãy cân bằng độ trễ và chi phí theo độ khó bài toán.',
        code: 'thinking: { type: "enabled", budget_tokens: 4000 }'
      },
      {
        id: 'kw-xml-tags', term: 'XML Tags & Structured Output', category: 'Prompting & 4D', courseId: 'building-with-the-claude-api',
        question: 'Tại sao Anthropic đặc biệt khuyên dùng thẻ XML trong prompt?',
        whatIsIt: 'Các thẻ như `<context>`, `<instructions>`, `<document>`, `<output_format>` tách bạch rạch ròi giữa **chỉ dẫn** và **dữ liệu đầu vào**, giúp Claude phân tích chính xác và chống nhầm lẫn/prompt injection.',
        misconception: 'Không cần tuân theo tên thẻ cố định — chỉ cần đặt tên rõ nghĩa và đóng mở nhất quán.',
        code: '<document>{{raw_text}}</document>\n<instructions>Tóm tắt thành 3 ý chính.</instructions>'
      },

      // 3. Claude Workspace
      {
        id: 'kw-projects', term: 'Projects & Project Knowledge', category: 'Claude Workspace', courseId: 'claude-101',
        question: 'Claude Projects khác gì đoạn chat thường?',
        whatIsIt: '**Project** gom chung tài liệu nền (Project Knowledge) và Custom Instructions cố định để mọi đoạn chat mới bên trong đều tự động thừa hưởng đúng ngữ cảnh dự án đó.',
        misconception: 'Đừng đẩy toàn bộ kho tài liệu không liên quan vào 1 Project — hãy tách Project theo từng sản phẩm hoặc vai trò công việc.',
        code: 'Project: "SwiftCourse" -> Knowledge: cheat_sheet.md + Design Rules'
      },
      {
        id: 'kw-artifacts', term: 'Artifacts', category: 'Claude Workspace', courseId: 'claude-101',
        question: 'Artifacts trong Claude dùng để làm gì?',
        whatIsIt: 'Cửa sổ hiển thị và tương tác độc lập bên cạnh khung chat dành cho nội dung hoàn chỉnh: web HTML/React chạy trực tiếp, sơ đồ Mermaid, SVG, hoặc tài liệu dài có thể chỉnh sửa theo phiên bản.',
        misconception: 'Artifacts không chỉ để xem code tĩnh — bạn có thể xem preview trực tiếp, tải xuống và lặp lại chỉnh sửa từng phần.',
        code: 'Chat: "Tạo dashboard tương tác" -> Claude xuất Artifact render live'
      },
      {
        id: 'kw-connectors', term: 'Connectors (Integrations)', category: 'Claude Workspace', courseId: 'claude-101',
        question: 'Connectors giúp Claude làm được gì vượt khỏi khung chat?',
        whatIsIt: 'Kết nối trực tiếp Claude với công cụ làm việc thật (Google Drive, GitHub, Slack, Calendar, MCP servers) để đọc dữ liệu cập nhật và thực hiện thao tác thay vì copy-paste thủ công.',
        misconception: 'Luôn kiểm tra quyền đọc/ghi và xác nhận trước khi cho phép gửi tin nhắn hoặc sửa dữ liệu bên ngoài.',
        code: 'Claude <-> Connector (GitHub / Drive / Slack / Custom MCP)'
      },

      // 4. Claude Code & Automation
      {
        id: 'kw-agentic-loop', term: 'Agentic Loop', category: 'Claude Code', courseId: 'claude-code-101',
        question: 'Agentic Loop trong Claude Code hoạt động như thế nào?',
        whatIsIt: 'Chu trình tự chủ lặp đi lặp lại: **Đọc ngữ cảnh → Lập kế hoạch → Gọi Tool (đọc file, sửa code, chạy test) → Quan sát kết quả → Tự sửa nếu lỗi** cho đến khi đạt tiêu chí hoàn thành.',
        misconception: 'Agent mạnh nhất khi có **vòng phản hồi tự kiểm chứng** (unit test, typecheck, linter) — nếu không có kiểm chứng, agent dễ dừng sớm với giả định sai.',
        code: 'Gather Context -> Take Action (Tool) -> Verify Result -> Repeat'
      },
      {
        id: 'kw-claudemd', term: 'CLAUDE.md', category: 'Claude Code', courseId: 'claude-code-101',
        question: 'File CLAUDE.md là gì và nên viết những gì vào đó?',
        whatIsIt: 'File cấu hình hướng dẫn dự án được Claude Code **tự động nạp vào đầu mỗi phiên**: lệnh build/test, cấu trúc thư mục, quy ước code và các lỗi cấm kỵ của repo.',
        misconception: 'Đừng biến `CLAUDE.md` thành tài liệu dài hàng nghìn dòng! Giữ ngắn gọn, cụ thể, có thể thực thi được; kiến thức chuyên sâu theo tác vụ nên tách sang `Skills`.',
        code: '# CLAUDE.md\n- Build: npm run build\n- Test: npm test\n- Style: TypeScript strict, no any'
      },
      {
        id: 'kw-explore-plan', term: 'Explore → Plan → Code → Commit', category: 'Claude Code', courseId: 'claude-code-101',
        question: 'Tại sao không nên bảo agent sửa code ngay lập tức?',
        whatIsIt: 'Quy trình 4 bước chuẩn: (1) **Explore** đọc file liên quan trước; (2) **Plan** thống nhất thiết kế ở Plan Mode; (3) **Code** triển khai + chạy test; (4) **Commit** rà diff và tạo commit sạch.',
        misconception: 'Bỏ qua bước Explore/Plan trên bài toán phức tạp thường làm agent sửa sai kiến trúc và tốn gấp 3 lần token để quay lại sửa.',
        code: '1. Read files -> 2. Plan Mode -> 3. Implement + Test -> 4. Review diff & Commit'
      },
      {
        id: 'kw-hooks', term: 'Hooks (PreToolUse / PostToolUse / Stop)', category: 'Claude Code', courseId: 'claude-code-in-action',
        question: 'Hooks khác gì lời nhắc trong CLAUDE.md?',
        whatIsIt: '**Hooks** là các lệnh shell chạy **bắt buộc theo cơ chế cứng (deterministic)** tại các sự kiện vòng đời: trước khi chạy tool (`PreToolUse`), sau khi sửa file (`PostToolUse` để auto-format/lint), hoặc trước khi kết thúc (`Stop`).',
        misconception: 'Lời nhắc trong `CLAUDE.md` chỉ mang tính gợi ý xác suất; còn **Hook đảm bảo 100% luôn thực thi** (ví dụ chặn `git push --force` hoặc cấm sửa `.env`).',
        code: 'PostToolUse (Edit) -> prettier --write $FILE\nPreToolUse (Bash)  -> block "rm -rf" / ".env"'
      },
      {
        id: 'kw-compact', term: 'Context Compaction (/compact)', category: 'Claude Code', courseId: 'claude-code-in-action',
        question: 'Khi nào cần dùng /compact hoặc /clear trong phiên dài?',
        whatIsIt: '`/compact` tóm tắt lại lịch sử hội thoại cũ để giải phóng dung lượng Context Window mà vẫn giữ các quyết định quan trọng; `/clear` xóa sạch để bắt đầu tác vụ hoàn toàn mới.',
        misconception: 'Đừng đợi tới khi context đầy 95% mới nén — nên `/compact` ngay tại điểm chuyển pha tự nhiên (ví dụ sau khi chốt Plan, trước khi viết code).',
        code: '/compact Giữ lại quyết định kiến trúc API và danh sách file cần sửa'
      },

      // 5. Skills & Subagents
      {
        id: 'kw-agent-skills', term: 'Agent Skills (SKILL.md)', category: 'Skills & Subagents', courseId: 'introduction-to-agent-skills',
        question: 'Agent Skill (SKILL.md) khác gì CLAUDE.md?',
        whatIsIt: '`CLAUDE.md` nạp cho **mọi phiên** của repo; còn **Agent Skill** là gói quy trình chuyên biệt (`SKILL.md` + scripts/references) chỉ kích hoạt khi gặp đúng loại công việc (vd: review PR, tạo PDF, deploy).',
        misconception: 'Một Skill tốt không chỉ mô tả khái niệm chung chung mà phải có `description` kích hoạt rõ ràng, các bước cụ thể và ranh giới không nên dùng.',
        code: '---\nname: pr-review\ndescription: Review pull requests for security and tests\n---'
      },
      {
        id: 'kw-progressive-disclosure', term: 'Progressive Disclosure', category: 'Skills & Subagents', courseId: 'introduction-to-agent-skills',
        question: 'Progressive Disclosure trong thiết kế Skills là gì?',
        whatIsIt: 'Kỹ thuật **nạp thông tin theo tầng**: ban đầu agent chỉ thấy tên + `description` cực ngắn (~vài chục token); chỉ khi cần dùng mới đọc `SKILL.md`, và chỉ đọc file tham chiếu chi tiết khi thực sự chạm tới nhánh đó.',
        misconception: 'Nhờ Progressive Disclosure, bạn có thể cài 50+ Skills mà không làm phình Context Window từ đầu phiên.',
        code: 'Level 1: YAML frontmatter -> Level 2: SKILL.md -> Level 3: references/*.md'
      },
      {
        id: 'kw-subagents', term: 'Subagents & Context Isolation', category: 'Skills & Subagents', courseId: 'introduction-to-subagents',
        question: 'Tại sao nên giao việc tìm kiếm/review nặng cho Subagent?',
        whatIsIt: '**Subagent** chạy trong một **Context Window hoàn toàn tách biệt (Context Isolation)**. Nó có thể đọc hàng chục file, chạy nhiều lệnh rồi chỉ trả về bản tóm tắt gọn sạch cho agent chính.',
        misconception: 'Subagent không chia sẻ toàn bộ lịch sử trò chuyện của agent cha trừ khi bạn truyền ngữ cảnh cần thiết trong prompt giao việc — nên prompt ủy quyền phải ghi rõ mục tiêu và định dạng kết quả cần trả về.',
        code: 'Parent Agent -> invoke_subagent("Code Reviewer") -> Summary report'
      },
      {
        id: 'kw-least-privilege', term: 'Least Privilege (allowed-tools)', category: 'Skills & Subagents', courseId: 'introduction-to-subagents',
        question: 'Nguyên tắc Least Privilege áp dụng cho Agent thế nào?',
        whatIsIt: 'Chỉ cấp cho Skill hoặc Subagent **đúng bộ công cụ tối thiểu** cần để hoàn thành nhiệm vụ (ví dụ subagent nghiên cứu/review chỉ được cấp tool Read/Grep, KHÔNG cấp quyền Write/Bash).',
        misconception: 'Cấp toàn quyền cho mọi subagent làm tăng rủi ro sửa nhầm file hoặc chạy lệnh phá hủy ngoài phạm vi giao việc.',
        code: 'allowed-tools: Read, Grep, Glob  # Read-only reviewer subagent'
      },

      // 6. Claude API, RAG & MCP
      {
        id: 'kw-tool-use', term: 'Tool Use (Function Calling)', category: 'Claude API & RAG', courseId: 'building-with-the-claude-api',
        question: 'Tool Use trong Claude API hoạt động theo luồng mấy bước?',
        whatIsIt: '(1) App gửi prompt + danh sách JSON Schema các tool; (2) Claude trả về `stop_reason: "tool_use"` kèm tên hàm & tham số JSON; (3) **Code của bạn** thực thi hàm thật và gửi lại `tool_result`; (4) Claude tổng hợp câu trả lời cuối.',
        misconception: '**Claude KHÔNG trực tiếp chạy code của bạn** — Claude chỉ sinh ra yêu cầu gọi hàm có cấu trúc, còn quyền thực thi luôn nằm trong tay ứng dụng của bạn.',
        code: 'App(tools) -> Claude(tool_use) -> App(execute) -> Claude(final answer)'
      },
      {
        id: 'kw-rag', term: 'RAG (Retrieval-Augmented Generation)', category: 'Claude API & RAG', courseId: 'building-with-the-claude-api',
        question: 'RAG khác gì Fine-tuning và khi nào chọn RAG?',
        whatIsIt: '**RAG** chia nhỏ tài liệu (chunking), lập chỉ mục (Vector + BM25), truy xuất các đoạn liên quan nhất lúc người dùng hỏi rồi đưa vào prompt cho Claude tổng hợp câu trả lời có căn cứ.',
        misconception: 'Đừng Fine-tune chỉ để "dạy kiến thức mới" — dữ liệu thay đổi thường xuyên (tài liệu công ty, sản phẩm, quy định) gần như luôn dùng **RAG** vì cập nhật tức thì và kiểm chứng được nguồn.',
        code: 'Query -> Hybrid Search (BM25 + Vector) -> Rerank Top-K -> Claude Prompt'
      },
      {
        id: 'kw-mcp', term: 'MCP (Model Context Protocol)', category: 'MCP & Agents', courseId: 'building-with-the-claude-api',
        question: 'MCP là gì và giải quyết vấn đề gì của hệ sinh thái AI?',
        whatIsIt: '**MCP** là giao thức mở chuẩn hóa cách AI Host (Claude, IDE, CLI) kết nối tới nguồn dữ liệu và công cụ (MCP Server) — giống như **"cổng USB-C cho AI"**: viết 1 MCP Server dùng được cho mọi AI client.',
        misconception: 'MCP không thay thế Tool Use mà **chuẩn hóa cách đóng gói, khám phá và phục vụ** Tools, Resources và Prompts qua biên giới client-server.',
        code: 'MCP Host (Claude / IDE) <-- JSON-RPC --> MCP Server (GitHub, DB, Lark...)'
      },
      {
        id: 'kw-prompt-caching', term: 'Prompt Caching', category: 'Claude API & RAG', courseId: 'building-with-the-claude-api',
        question: 'Prompt Caching tiết kiệm chi phí và độ trễ như thế nào?',
        whatIsIt: 'Đánh dấu `cache_control: { type: "ephemeral" }` ở cuối phần tiền tố tĩnh dài (system prompt, danh sách tools, tài liệu lớn). Các request tiếp theo dùng chung prefix sẽ đọc lại từ cache với **chi phí giảm tới ~90%** và tốc độ phản hồi nhanh hơn hẳn.',
        misconception: 'Thứ tự rất quan trọng: luôn đặt phần **tĩnh (ít đổi)** ở đầu prompt và phần **động (câu hỏi người dùng)** ở cuối để không làm vỡ cache prefix.',
        code: '{ type: "text", text: largeDocs, cache_control: { type: "ephemeral" } }'
      },
      {
        id: 'kw-evals', term: 'Prompt Evaluation (Evals)', category: 'Claude API & RAG', courseId: 'building-with-the-claude-api',
        question: 'Tại sao xây ứng dụng Claude production bắt buộc phải có Evals?',
        whatIsIt: 'Thay vì thử tay 2–3 câu rồi đoán prompt đã tốt, **Evals** chạy tự động trên tập test cases (golden dataset) và chấm điểm bằng **Code Grader** (JSON hợp lệ, regex, unit test) hoặc **Model Grader** (rubric) mỗi khi đổi prompt/model.',
        misconception: 'Không có Evals thì mỗi lần sửa prompt để vá 1 lỗi rất dễ âm thầm làm hỏng 5 trường hợp cũ (regression).',
        code: 'Dataset (50 cases) -> Run Prompt -> Code/Model Grader -> Pass Rate %'
      }
    ];

    const state = {
      view: 'map',           // 'map' | 'notes' | 'guides' | 'glossary'
      courseId: COURSES[0].id,
      readMode: 'full',      // 'full' | 'lesson' | 'raw'
      lessonIndex: 0,        // used in 'lesson' mode
      glossaryCat: 'all',
      glossaryQuery: '',
      sidebarOpen: window.innerWidth > 900,
      theme: localStorage.getItem('ca_theme') || 'light',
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
      btn.setAttribute('aria-label', state.theme === 'dark' ? 'Chuyển sang giao diện sáng' : 'Chuyển sang giao diện tối');
      btn.innerHTML = state.theme === 'dark'
        ? '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>'
        : '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>';
    }
    function toggleTheme() {
      document.documentElement.classList.add('no-transitions');
      state.theme = state.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', state.theme);
      localStorage.setItem('ca_theme', state.theme);
      updateThemeBtn();
      void document.documentElement.offsetHeight;
      requestAnimationFrame(() => document.documentElement.classList.remove('no-transitions'));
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
      document.getElementById('tab-glossary').classList.toggle('active', view === 'glossary');
      document.getElementById('m-tab-map').classList.toggle('active', view === 'map');
      document.getElementById('m-tab-notes').classList.toggle('active', view === 'notes');
      document.getElementById('m-tab-guides').classList.toggle('active', view === 'guides');
      document.getElementById('m-tab-glossary').classList.toggle('active', view === 'glossary');
      document.getElementById('btn-sidebar').style.display = (view === 'map' || view === 'glossary') ? 'none' : 'inline-flex';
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
      } else if (state.view === 'glossary') {
        app.innerHTML = renderGlossaryView();
      } else {
        app.innerHTML = renderReaderView();
        pairQASections(app.querySelector('.prose'));
      }
    }

    function setGlossaryCat(cat) {
      state.glossaryCat = cat;
      renderGlossaryCardsOnly();
    }

    function setGlossaryQuery(q) {
      state.glossaryQuery = q;
      renderGlossaryCardsOnly();
    }

    function renderGlossaryCardsOnly() {
      const pillsEl = document.getElementById('glossary-cat-pills');
      const gridEl = document.getElementById('glossary-grid');
      if (!pillsEl || !gridEl) return;

      const cats = ['all', ...Array.from(new Set(GLOSSARY.map(g => g.category)))];
      pillsEl.innerHTML = cats.map(cat => {
        const label = cat === 'all' ? `Tất cả (${GLOSSARY.length})` : cat;
        return `<button type="button" class="filter-pill" aria-pressed="${state.glossaryCat === cat}" onclick="setGlossaryCat('${cat.replace(/'/g, "\\'")}')">${escapeHtml(label)}</button>`;
      }).join('');

      const q = state.glossaryQuery.trim().toLowerCase();
      const filtered = GLOSSARY.filter(g => {
        if (state.glossaryCat !== 'all' && g.category !== state.glossaryCat) return false;
        if (!q) return true;
        return g.term.toLowerCase().includes(q)
          || g.question.toLowerCase().includes(q)
          || g.whatIsIt.toLowerCase().includes(q)
          || g.misconception.toLowerCase().includes(q);
      });

      if (!filtered.length) {
        gridEl.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:40px 20px;color:var(--text-muted);">Không tìm thấy từ khóa khớp với "<strong>${escapeHtml(state.glossaryQuery)}</strong>".</div>`;
        return;
      }

      gridEl.innerHTML = filtered.map(g => `
        <article class="glossary-card" id="${g.id}">
          <div class="glossary-card-head">
            <h2 class="glossary-term">${escapeHtml(g.term)}</h2>
            <span class="glossary-cat">${escapeHtml(g.category)}</span>
          </div>
          <p class="glossary-question">${renderInline(g.question)}</p>
          <p class="glossary-body">${renderInline(g.whatIsIt).replace(/\n/g, '<br>')}</p>
          <div class="glossary-myth">
            <strong>Hiểu lầm phổ biến / Bản chất:</strong> ${renderInline(g.misconception)}
          </div>
          <pre class="glossary-code"><code>${escapeHtml(g.code)}</code></pre>
          <div style="margin-top:auto;padding-top:6px;display:flex;justify-content:flex-end;gap:8px;">
            <button type="button" class="btn-secondary" style="height:32px;font-size:0.8rem;padding:0 12px;" onclick="goView('guides', '${g.courseId}')">Study Guide</button>
            <button type="button" class="btn-secondary" style="height:32px;font-size:0.8rem;padding:0 12px;" onclick="goView('notes', '${g.courseId}')">Xem khóa học</button>
          </div>
        </article>
      `).join('');
    }

    function renderGlossaryView() {
      setTimeout(renderGlossaryCardsOnly, 0);
      return `
        <section class="map-view">
          <div class="map-hero" style="margin-bottom:20px;padding-bottom:18px;">
            <div>
              <h1>Từ điển Khái niệm &amp; Từ khóa Claude / AI</h1>
              <p>Giải thích rõ bản chất của ${GLOSSARY.length} khái niệm cốt lõi xuyên suốt 8 khóa học Claude Academy (Context Window, 4D, CLAUDE.md, Hooks, Agent Skills, Subagents, RAG, MCP, Prompt Caching, Evals...) kèm đính chính các hiểu lầm phổ biến.</p>
            </div>
          </div>
          <div class="glossary-toolbar">
            <input type="search" class="glossary-search" value="${escapeHtml(state.glossaryQuery)}" placeholder="Lọc từ khóa (vd: MCP, RAG, Hooks, CLAUDE.md, Subagent, Caching)..." oninput="setGlossaryQuery(this.value)" aria-label="Lọc từ khóa trong từ điển" />
            <div class="pill-group" id="glossary-cat-pills" role="group" aria-label="Lọc theo nhóm từ khóa"></div>
          </div>
          <div class="glossary-grid" id="glossary-grid"></div>
        </section>
      `;
    }

    function openGlossaryFromSearch(gid) {
      closeSearch();
      state.glossaryCat = 'all';
      state.glossaryQuery = '';
      goView('glossary');
      setTimeout(() => {
        const el = document.getElementById(gid);
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }, 80);
    }

    function renderMapView() {
      const totalH1 = COURSES.reduce((acc, c) => acc + c.notes_headings.filter(h => h.level === 1).length, 0);
      const checkedCount = Object.values(state.checks).filter(Boolean).length;
      return `
        <section class="map-view">
          <div class="map-hero">
            <div>
              <h1>Lộ trình học tập Claude Academy</h1>
              <p>Tổng hợp 100% nội dung gốc từ 8 khóa học chi tiết (<code>*-notes.md</code>) và 8 tài liệu ôn thi (<code>study-guides/</code>) — đồng bộ giao diện với Swift Atlas.</p>
            </div>
            <div style="display:flex;gap:10px;flex-wrap:wrap;">
              <button type="button" class="btn-secondary" onclick="goView('guides', '${COURSES[0].id}')">Mở Study Guides</button>
              <button type="button" class="btn-primary" style="flex:none;" onclick="goView('notes', '${COURSES[0].id}')">Bắt đầu học ngay</button>
            </div>
          </div>

          <div class="stat-strip">
            <div class="stat-tile">
              <div class="stat-tile-label">Khóa học chi tiết</div>
              <strong class="tabular">8</strong>
              <div class="stat-tile-sub">Từ AI Foundations tới Claude API</div>
            </div>
            <div class="stat-tile">
              <div class="stat-tile-label">Tổng số chuyên đề</div>
              <strong class="tabular">136</strong>
              <div class="stat-tile-sub">${totalH1} mục bài học chính</div>
            </div>
            <div class="stat-tile">
              <div class="stat-tile-label">Tài liệu ôn thi</div>
              <strong class="tabular">8</strong>
              <div class="stat-tile-sub">Study Guides kèm Q&amp;A tự kiểm tra</div>
            </div>
            <div class="stat-tile">
              <div class="stat-tile-label">Mục checklist đã tick</div>
              <strong class="tabular">${checkedCount}</strong>
              <div class="stat-tile-sub">Tự động lưu trong trình duyệt</div>
            </div>
          </div>

          <h2 class="map-section-title">Lộ trình 8 khóa học chi tiết <span class="badge">100% nội dung .md</span></h2>
          <div class="course-map-grid">
            ${COURSES.map(c => {
              const h1s = c.notes_headings.filter(h => h.level === 1);
              return `
                <article class="course-node">
                  <div class="course-node-head">
                    <span class="step-badge tabular">Bước 0${c.step}</span>
                    <span class="lesson-count-tag">${escapeHtml(c.lessons_label)}</span>
                  </div>
                  <div>
                    <h3>${escapeHtml(c.title)}</h3>
                    <p>${escapeHtml(c.focus)}</p>
                  </div>
                  <div class="lesson-pills" title="Nhấp vào từng bài để nhảy thẳng tới nội dung">
                    ${h1s.map((h, idx) => `
                      <button type="button" class="lesson-pill" onclick="openLessonFromMap('${c.id}', '${h.slug}', ${idx})" title="${escapeHtml(h.title)}">
                        ${escapeHtml(h.title)}
                      </button>
                    `).join('')}
                  </div>
                  <div class="course-node-actions">
                    <button type="button" class="btn-primary" onclick="goView('notes', '${c.id}')">Đọc toàn bộ (${h1s.length} mục)</button>
                    <button type="button" class="btn-secondary" onclick="goView('guides', '${c.id}')">Tóm tắt</button>
                  </div>
                </article>
              `;
            }).join('')}
          </div>

          <h2 class="map-section-title">Khu vực Tóm tắt &amp; Ôn thi (study-guides/) <span class="badge">8 tài liệu</span></h2>
          <div class="course-map-grid">
            ${COURSES.map(c => `
              <article class="course-node">
                <div class="course-node-head">
                  <span class="step-badge tabular">Guide 0${c.step}</span>
                  <span class="lesson-count-tag">${escapeHtml(c.guide_file)}</span>
                </div>
                <div>
                  <h3>Tóm tắt: ${escapeHtml(c.title)}</h3>
                  <p>${escapeHtml(c.focus)}</p>
                </div>
                <div class="course-node-actions">
                  <button type="button" class="btn-primary" onclick="goView('guides', '${c.id}')">Mở Study Guide</button>
                  <button type="button" class="btn-secondary" onclick="goView('notes', '${c.id}')">Bài chi tiết</button>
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
      for (const g of GLOSSARY) {
        if (g.term.toLowerCase().includes(q) || g.question.toLowerCase().includes(q) || g.whatIsIt.toLowerCase().includes(q)) {
          hits.push({
            kind: 'glossary', glossaryId: g.id, courseTitle: g.category,
            title: g.term, slug: null, snippet: g.question
          });
        }
      }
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
      box.innerHTML = top.map(h => h.kind === 'glossary'
        ? `
          <button class="search-hit" onclick="openGlossaryFromSearch('${h.glossaryId}')">
            <div class="search-hit-meta">TỪ ĐIỂN · ${escapeHtml(h.courseTitle)}</div>
            <div class="search-hit-title">${escapeHtml(h.title)}</div>
            <div class="search-hit-snippet">${escapeHtml(h.snippet)}</div>
          </button>
        `
        : `
          <button class="search-hit" onclick="closeSearch(); goView('${h.kind}', '${h.courseId}', ${h.slug ? `'${h.slug}'` : 'null'})">
            <div class="search-hit-meta">${h.kind === 'guides' ? 'STUDY GUIDE' : 'CHI TIẾT'} · ${escapeHtml(h.courseTitle)}</div>
            <div class="search-hit-title">${escapeHtml(h.title)}</div>
            <div class="search-hit-snippet">${escapeHtml(h.snippet)}</div>
          </button>
        `
      ).join('');
    }

    /* === KEYBOARD SHORTCUTS === */
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        openSearch();
        return;
      }
      const tag = (e.target.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea') {
        if (e.key === 'Escape') closeSearch();
        return;
      }
      if (e.key === 'Escape') { closeSearch(); return; }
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
