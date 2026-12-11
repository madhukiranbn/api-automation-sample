#!/usr/bin/env python3
"""Detailed test report from TRX / JUnit XML, with AI-linked failures highlighted.

Usage: report.py <results_dir> <ai_changed_files.txt> <out_dir>
Optional env: REPORT_TITLE, REPORT_BRANCH, REPORT_SHA, REPORT_RUN_URL
Writes <out_dir>/report.md (full report), <out_dir>/report.json, and appends a summary to
$GITHUB_STEP_SUMMARY. A failing test is "AI-linked" when the stem of an AI-changed file (e.g.
TenantsControllerTests) appears in the test's class/name. Always exits 0 (the test step decides pass/fail).
Python stdlib only.
"""
import datetime
import glob
import json
import os
import sys
import xml.etree.ElementTree as ET

MAX_ROWS = 3000
MSG_LIMIT = 1500
TRACE_LIMIT = 2500
FAILED = {"Failed", "Error", "Timeout", "Aborted"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def secs(text):
    """'00:00:01.2345670' -> seconds."""
    try:
        h, m, s = (text or "").split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    except Exception:
        return 0.0


def norm(outcome):
    if outcome == "Passed":
        return "Passed"
    if outcome in FAILED:
        return "Failed"
    return "Skipped"


def parse_trx(path):
    root = ET.parse(path).getroot()
    classes = {}
    for el in root.iter():
        if local(el.tag) == "UnitTest":
            for c in el.iter():
                if local(c.tag) == "TestMethod":
                    classes[el.get("id")] = c.get("className", "")
    for el in root.iter():
        if local(el.tag) == "UnitTestResult":
            msg = trace = ""
            for c in el.iter():
                t = local(c.tag)
                if t == "Message":
                    msg = (c.text or "").strip()
                elif t == "StackTrace":
                    trace = (c.text or "").strip()
            yield {"name": el.get("testName", ""), "class": classes.get(el.get("testId"), ""),
                   "outcome": norm(el.get("outcome", "")), "seconds": secs(el.get("duration")),
                   "message": msg, "trace": trace}


def parse_junit(path):
    root = ET.parse(path).getroot()
    for tc in root.iter("testcase"):
        bad = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
        skipped = tc.find("skipped") is not None
        try:
            seconds = float(tc.get("time", "0"))
        except ValueError:
            seconds = 0.0
        yield {"name": tc.get("name", ""), "class": tc.get("classname", ""),
               "outcome": "Failed" if bad is not None else ("Skipped" if skipped else "Passed"),
               "seconds": seconds,
               "message": ((bad.get("message") or "") if bad is not None else ""),
               "trace": ((bad.text or "").strip() if bad is not None else "")}


def esc(text):
    return str(text).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def clip(text, limit):
    return text if len(text) <= limit else text[:limit] + "\n... [truncated]"


def fmt_secs(value):
    return f"{value:.2f}s" if value < 120 else f"{value / 60:.1f}min"


def failure_block(t):
    lines = [f"- **{t['class']}.{t['name']}** ({fmt_secs(t['seconds'])})", "",
             "  ~~~text", "  " + clip(t["message"] or "(no message)", MSG_LIMIT).replace("\n", "\n  "), "  ~~~"]
    if t["trace"]:
        lines += ["", "  <details><summary>Stack trace</summary>", "", "  ~~~text",
                  "  " + clip(t["trace"], TRACE_LIMIT).replace("\n", "\n  "), "  ~~~", "", "  </details>"]
    return lines + [""]


def main():
    results_dir, changed_file, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    changed = []
    if os.path.exists(changed_file):
        changed = [l.strip() for l in open(changed_file, encoding="utf-8") if l.strip()]
    stems = {os.path.basename(c).split(".")[0].lower() for c in changed
             if len(os.path.basename(c).split(".")[0]) >= 4}

    tests = []
    for p in glob.glob(f"{results_dir}/**/*.trx", recursive=True):
        try:
            tests += list(parse_trx(p))
        except ET.ParseError:
            pass
    for p in glob.glob(f"{results_dir}/**/*.xml", recursive=True):
        try:
            tests += list(parse_junit(p))
        except ET.ParseError:
            pass

    failed = [t for t in tests if t["outcome"] == "Failed"]
    for t in failed:
        hay = f"{t['class']} {t['name']}".lower()
        t["ai_linked"] = any(s in hay for s in stems)
    ai_failed = [t for t in failed if t["ai_linked"]]
    other_failed = [t for t in failed if not t["ai_linked"]]
    passed = sum(1 for t in tests if t["outcome"] == "Passed")
    skipped = sum(1 for t in tests if t["outcome"] == "Skipped")
    total_secs = sum(t["seconds"] for t in tests)

    title = os.environ.get("REPORT_TITLE", "Automation test report")
    repo_url = os.environ.get("REPORT_REPO_URL", "").rstrip("/")
    sha = os.environ.get("REPORT_SHA", "") or ""

    # Pull request found for the branch (written by the workflow as "<number>|<url>")
    pr_text = "none found (branch pushed without a pull request)"
    pr_file = os.path.join(out, "ai_pr.txt")
    if os.path.exists(pr_file):
        pr_raw = open(pr_file, encoding="utf-8").read().strip()
        if "|" in pr_raw:
            num, url = pr_raw.split("|", 1)
            pr_text = f"[#{num}]({url})"
    commit_text = f"[`{sha[:8]}`]({repo_url}/commit/{sha})" if repo_url and sha else (sha[:8] or "n/a")

    meta = [("Branch", os.environ.get("REPORT_BRANCH", "n/a")),
            ("Pull request (QA tests)", pr_text),
            ("Head commit (QA push)", commit_text),
            ("Pushed / triggered by (QA)", os.environ.get("REPORT_ACTOR", "n/a")),
            ("Trigger", os.environ.get("REPORT_EVENT", "n/a")),
            ("Generated (UTC)", datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M")),
            ("Run", os.environ.get("REPORT_RUN_URL", "n/a"))]

    # Commits on the branch that are not on the QA branch (the test-change push)
    base_name = os.environ.get("REPORT_BASE", "Development")

    # Developer side: code commits (and their pull requests) that this test update responds to
    dev_lines = ["", "## Developer change under test (code commits and pull requests analysed)", ""]
    dev_rows = []
    dev_file = os.path.join(out, "dev_changes.json")
    if os.path.exists(dev_file):
        try:
            dev_items = json.load(open(dev_file, encoding="utf-8"))
        except ValueError:
            dev_items = []
        for d in dev_items[:60]:
            sha_d = d.get("sha", "")
            link = f"[`{sha_d[:8]}`]({repo_url}/commit/{sha_d})" if repo_url and sha_d else f"`{sha_d[:8]}`"
            if d.get("pr_number") and d.get("pr_url"):
                pr_cell = f"[#{d['pr_number']}]({d['pr_url']}) {esc(d.get('pr_title', ''))}"
            else:
                pr_cell = "_no PR found (direct push)_"
            dev_rows.append(f"| {link} | {esc(d.get('author', ''))} | {esc(d.get('date', ''))} | "
                            f"{esc(d.get('subject', ''))} | {pr_cell} |")
    if dev_rows:
        dev_lines += ["| Commit | Author | Date | Message | Pull request |", "|---|---|---|---|---|"] + dev_rows
    else:
        dev_lines += ["_Not available: no analysis record was found for this branch (the branch name must be "
                      "`ai/test-updates-YYYY-MM-DD` matching the analysis date), or this is a baseline run._"]

    commit_lines = dev_lines + ["", f"## Test-change push by QA (commits on this branch not on {base_name})", ""]
    rows_c = []
    commits_file = os.path.join(out, "ai_commits.txt")
    if os.path.exists(commits_file):
        for line in open(commits_file, encoding="utf-8"):
            parts = line.rstrip("\n").split("|", 3)
            if len(parts) == 4:
                h, author, date, subject = parts
                link = f"[`{h[:8]}`]({repo_url}/commit/{h})" if repo_url else f"`{h[:8]}`"
                rows_c.append(f"| {link} | {esc(author)} | {esc(date)} | {esc(subject)} |")
    if rows_c:
        commit_lines += ["| Commit | Author | Date | Message |", "|---|---|---|---|"] + rows_c
    else:
        commit_lines += [f"_No commits ahead of {base_name} (baseline run)._"]

    head = ([f"# {title}", "", "| | |", "|---|---|"] + [f"| **{k}** | {v if k in ('Pull request (QA tests)', 'Head commit (QA push)') else esc(v)} |" for k, v in meta]
            + commit_lines + ["", "## Summary", ""])
    if not tests:
        head += ["> **No test results were produced.** The build or validation step probably failed, or the tests "
                 "did not run. Open the run logs for details.", ""]
    head += ["| Total | Passed | Failed | Skipped | Duration | **Failed in AI-modified tests** |",
             "|---|---|---|---|---|---|",
             f"| {len(tests)} | {passed} | {len(failed)} | {skipped} | {fmt_secs(total_secs)} | **{len(ai_failed)}** |", "",
             "## AI-modified test files", ""] + ([f"- `{c}`" for c in changed] or ["_none_"]) + [""]

    body = []
    if ai_failed:
        body += ["## :rotating_light: Failures likely caused by AI-generated updates (review first)", ""]
        for t in ai_failed:
            body += failure_block(t)
    if other_failed:
        body += ["## Other failures (possible regressions or pre-existing)", ""]
        for t in other_failed:
            body += failure_block(t)

    by_class = {}
    for t in tests:
        c = by_class.setdefault(t["class"] or "(unknown)", {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "secs": 0.0})
        c["total"] += 1
        c["secs"] += t["seconds"]
        c[{"Passed": "passed", "Failed": "failed", "Skipped": "skipped"}[t["outcome"]]] += 1
    if by_class:
        body += ["## Results by test class", "", "| Class | Total | Passed | Failed | Skipped | Time |", "|---|---|---|---|---|---|"]
        for name, c in sorted(by_class.items(), key=lambda kv: (-kv[1]["failed"], kv[0])):
            flag = " :x:" if c["failed"] else ""
            body.append(f"| {esc(name)}{flag} | {c['total']} | {c['passed']} | {c['failed']} | {c['skipped']} | {fmt_secs(c['secs'])} |")
        body.append("")

    summary_md = "\n".join(head + body) + "\n"

    rows = []
    if tests:
        rows += [f"<details><summary>All tests ({len(tests)})</summary>", "",
                 "| Test | Class | Outcome | Time |", "|---|---|---|---|"]
        ordered = sorted(tests, key=lambda t: (t["outcome"] != "Failed", t["class"], t["name"]))
        for t in ordered[:MAX_ROWS]:
            icon = {"Passed": ":white_check_mark:", "Failed": ":x:", "Skipped": ":fast_forward:"}[t["outcome"]]
            rows.append(f"| {esc(t['name'])} | {esc(t['class'])} | {icon} {t['outcome']} | {fmt_secs(t['seconds'])} |")
        if len(tests) > MAX_ROWS:
            rows.append(f"| _{len(tests) - MAX_ROWS} more not listed_ | | | |")
        rows += ["", "</details>", ""]
    full_md = summary_md + "\n".join(rows) + "\n"

    open(f"{out}/report.md", "w", encoding="utf-8").write(full_md)
    json.dump({"total": len(tests), "passed": passed, "failed": len(failed), "skipped": skipped,
               "ai_failed": len(ai_failed), "duration_seconds": round(total_secs, 2),
               "ai_changed_files": changed,
               "failures": [{k: t[k] for k in ("class", "name", "message", "ai_linked")} for t in failed]},
              open(f"{out}/report.json", "w", encoding="utf-8"), indent=2)

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:  # GitHub caps a step summary at 1 MiB; fall back to the short form if needed
        text = full_md if len(full_md.encode("utf-8")) < 900_000 else summary_md
        open(step_summary, "a", encoding="utf-8").write(text)
    print(summary_md)


if __name__ == "__main__":
    main()
