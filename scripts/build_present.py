"""Dựng ket-qua/present.pdf (5 slide) và phần số liệu của report/team/group_report.md từ hồ sơ trong ket-qua/.

Chỉ đọc các tệp nhóm đã nộp (thresholds.yaml, flags_0N.csv, audit_log.csv, check_report.md,
flags_holdout.csv, qc6.csv, decision.md). Không đọc data/, không dán ảnh dữ liệu: slide chỉ có bảng và số.
Tệp nào chưa có thì slide ghi rõ "chưa có", còn group_report giữ dấu '...' để labkit tiếp tục báo thiếu.

    python scripts/build_present.py                 # cả PDF và group_report
    python scripts/build_present.py --only pdf      # chỉ PDF
    python scripts/build_present.py --only report   # chỉ group_report.md
"""

import argparse
import csv
from collections import Counter, OrderedDict
from pathlib import Path
import re
import sys
import textwrap

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ket-qua"
REPORT = ROOT / "report/team/group_report.md"
RULES = ("calib_step", "moving_only", "size_plausible", "size_drift", "implied_speed", "no_support")
AUTO_BEGIN, AUTO_END = "<!-- auto:build_present begin -->", "<!-- auto:build_present end -->"
BUDGET = 30


# ---------------------------------------------------------------- đọc hồ sơ

def read_csv(name):
    path = OUT / name
    if not (path.is_file() and path.stat().st_size):
        return None
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def seq_key(value):
    """'sequence_01', 'seq01', '01', '1' -> '01'."""
    digits = re.findall(r"\d+", str(value))
    return digits[-1].zfill(2) if digits else str(value).strip()


def read_thresholds():
    path = OUT / "thresholds.yaml"
    if not path.is_file():
        return None
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Za-z_]+):\s*([^#]*?)\s*#\s*lý do:\s*(.+)$", line)
        if m:
            rows.append((m.group(1), m.group(2), m.group(3).strip()))
    return rows


def md_table(path):
    """Bảng markdown đầu tiên có dữ liệu -> (header, rows)."""
    if not path.is_file():
        return None, []
    header, rows = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s.startswith("|"):
            if header and rows:
                break
            continue
        cells = [plain(c) for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c or "-") for c in cells):
            continue
        if header is None:
            header = cells
        elif any(cells) and "Release / Hold / Rework" not in s:
            rows.append(cells)
    return header, rows


def plain(text):
    """Bỏ định dạng markdown (**đậm**, `mã`) để in lên slide."""
    return re.sub(r"\*\*|`", "", text).strip()


def check_report_sync():
    """Các gạch đầu dòng ngay sau dòng 'Phân biệt đồng bộ và calibration' trong check_report.md.
    Mẫu cũ ghi số ngay trên dòng đó (không có '…') thì lấy chính dòng đó."""
    path = OUT / "check_report.md"
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if not line.startswith("Phân biệt đồng bộ"):
            continue
        bullets = []
        for nxt in lines[i + 1:]:
            if nxt.lstrip().startswith(("- ", "* ")):
                bullets.append(plain(nxt.lstrip()[2:]))
            elif nxt.strip() and bullets:
                break
        if bullets:
            return bullets
        return [plain(line)] if "…" not in line and re.search(r"\d", line) else []
    return []


def load():
    flags = []
    for i in range(1, 5):
        for row in read_csv(f"flags_0{i}.csv") or []:
            row["_seq"] = f"0{i}"
            flags.append(row)
    return {
        "thresholds": read_thresholds(),
        "flags": flags,
        "has_flags": any((OUT / f"flags_0{i}.csv").is_file() for i in range(1, 5)),
        "audit": read_csv("audit_log.csv"),
        "holdout": read_csv("flags_holdout.csv"),
        "qc6": read_csv("qc6.csv"),
        "decision": md_table(OUT / "decision.md"),
        "sync": check_report_sync(),
    }


# ---------------------------------------------------------------- tổng hợp số

def precision_table(flags):
    table = OrderedDict((r, Counter()) for r in RULES)
    for f in flags:
        c = table.setdefault(f.get("rule", "?"), Counter())
        c["flags"] += 1
        if f.get("checked") == "yes":
            c["seen"] += 1
            c["ok"] += f.get("correct") == "yes"
            c["bad"] += f.get("correct") == "no"
    return table


def audit_finding(audit, flag):
    """Dòng audit_log của cờ: cùng sequence và track; cờ cấp camera thì cùng camera, frame trong khoảng cờ."""
    seq, track, cam = seq_key(flag.get("seq") or flag["_seq"]), str(flag.get("track_id") or "").strip(), flag.get("cam")
    lo, hi = flag.get("frame_from", ""), flag.get("frame_to") or flag.get("frame_from", "")
    for row in audit or []:
        if seq_key(row.get("seq")) != seq:
            continue
        if track and str(row.get("track_id")).strip() == track:
            return row
        if not track and cam and row.get("cam") == cam:
            f = row.get("frame", "")
            if not (lo.isdigit() and hi.isdigit() and f.isdigit()) or int(lo) <= int(f) <= int(hi):
                return row
    return None


def pick_examples(flags, audit):
    good = next((f for f in flags if f.get("checked") == "yes" and f.get("correct") == "yes"), None)
    bad = next((f for f in flags if f.get("checked") == "yes" and f.get("correct") == "no"), None)
    return [(label, f, audit_finding(audit, f) if f else None) for label, f in (("Cờ đúng", good), ("Cờ sai", bad))]


def flag_where(f):
    frames = f.get("frame_from", "")
    if f.get("frame_to") and f.get("frame_to") != frames:
        frames = f"{frames}–{f['frame_to']}"
    parts = [f"seq{seq_key(f.get('seq') or f.get('_seq'))}", f.get("cam"),
             f"track {f['track_id']}" if f.get("track_id") else None, f"frame {frames}"]
    return " ".join(p for p in parts if p)


def calib_sync_rows(qc6):
    rows = []
    for r in qc6 or []:
        if r.get("calib_step_frame", "").strip() or r.get("sync_signature") == "co":
            kind = "calibration" if r.get("calib_step_frame", "").strip() else "đồng bộ"
            rows.append([f"seq{seq_key(r['seq'])}", r["cam"], kind, r.get("calib_step_frame") or "-",
                         r.get("main_root_cause", ""), r.get("verdict", "")])
    return rows


# ---------------------------------------------------------------- PDF

def build_pdf(d, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
    except ImportError:
        sys.exit("Cần matplotlib: python -m pip install -r requirements.txt")

    plt.rcParams["font.family"] = "DejaVu Sans"  # có sẵn trong matplotlib, đủ dấu tiếng Việt
    navy, grey, amber = "#1a3355", "#667085", "#b54708"

    def slide(pdf, num, title, subtitle=None):
        fig = plt.figure(figsize=(13.33, 7.5))
        fig.patch.set_facecolor("white")
        fig.text(0.04, 0.92, f"{num}/5", color=grey, fontsize=13)
        fig.text(0.09, 0.92, title, color=navy, fontsize=24, weight="bold")
        if subtitle:
            fig.text(0.09, 0.875, subtitle, color=grey, fontsize=12)
        fig.text(0.04, 0.03, "Nhóm Seal · Day 27 Kiểm định hợp nhất Camera–LiDAR", color=grey, fontsize=9)
        return fig

    def table(fig, header, rows, box=(0.04, 0.12, 0.92, 0.72), widths=None, font=11, maxlen=None):
        ax = fig.add_axes(box)
        ax.axis("off")
        if not rows:
            ax.text(0.5, 0.5, "chưa có dữ liệu", ha="center", va="center", fontsize=16, color=amber)
            return
        widths = widths or [1 / len(header)] * len(header)
        rows = [[str(c) if not maxlen or len(str(c)) <= maxlen else str(c)[:maxlen - 1].rstrip() + "…" for c in r]
                for r in rows]

        def layout(font):
            # số ký tự vừa một dòng của cột: bề rộng cột (inch) * 72 / (cỡ chữ * 0.6)
            chars = [max(6, int(w * box[2] * fig.get_figwidth() * 72 / (font * 0.6))) for w in widths]
            cells = [["\n".join(textwrap.wrap(c, n)) or "" for c, n in zip(r, chars)] for r in rows]
            line_h = font * 1.45 / 72 / (box[3] * fig.get_figheight())  # một dòng chữ, theo tỉ lệ chiều cao trục
            lines = [max(c.count("\n") + 1 for c in r) for r in cells]
            return cells, line_h, lines, line_h * (1.6 + sum(n + 0.6 for n in lines))

        cells, line_h, lines, total = layout(font)
        while total > 1 and font > 7:  # co chữ đến khi bảng vừa khung
            font -= 0.5
            cells, line_h, lines, total = layout(font)
        t = ax.table(cellText=cells, colLabels=header, colWidths=widths, loc="upper center", cellLoc="left")
        t.auto_set_font_size(False)
        t.set_fontsize(font)
        for (r, _), cell in t.get_celld().items():
            cell.PAD = 0.03
            cell.set_edgecolor("#d0d5dd")
            cell.set_height(line_h * ((1 if r == 0 else lines[r - 1]) + 0.6))
            if r == 0:
                cell.set_facecolor(navy)
                cell.get_text().set_color("white")
                cell.get_text().set_weight("bold")

    def note(fig, text, y=0.08, color=None):
        fig.text(0.04, y, text, fontsize=12, color=color or "black")

    path.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(path) as pdf:
        # 1. Ngưỡng và lý do
        fig = slide(pdf, 1, "Ngưỡng đã khóa và lý do", "ket-qua/thresholds.yaml · tag lock-d27 · calib_deg = 0,5° giữ nguyên")
        th = d["thresholds"] or []
        table(fig, ["Ngưỡng", "Giá trị", "Lý do (số từ track_health_01..04)"],
              [[k, v, r] for k, v, r in th], widths=[0.17, 0.1, 0.73], font=10)
        pdf.savefig(fig); plt.close(fig)

        # 2. Một cờ đúng, một cờ sai
        prec = precision_table(d["flags"])
        fig = slide(pdf, 2, "Bộ kiểm tra: một cờ đúng, một cờ sai", "ket-qua/flags_01..04.csv · audit_log.csv · precision trên seq01–04, seq05 ở slide 4")
        rows = []
        for label, f, a in pick_examples(d["flags"], d["audit"]):
            if f is None:
                rows.append([label, "chưa có cờ đã xem", "", ""])
            else:
                rows.append([label, f"{f.get('rule')} · {flag_where(f)}", f.get("value", ""),
                             (a or {}).get("finding", "chưa có dòng audit_log")])
        table(fig, ["", "Luật · vị trí", "Giá trị", "Phát hiện khi mở ảnh"], rows,
              box=(0.04, 0.47, 0.92, 0.37), widths=[0.08, 0.3, 0.12, 0.5], maxlen=230)
        prow = [[r, c["flags"], c["seen"], c["ok"], c["bad"], f"{c['ok']}/{c['seen']}" if c["seen"] else "chưa xem"]
                for r, c in prec.items()] if d["has_flags"] else []
        table(fig, ["Luật", "Cờ báo", "Đã xem", "Đúng", "Sai", "Precision"], prow,
              box=(0.04, 0.07, 0.92, 0.37), widths=[0.3, 0.14, 0.14, 0.14, 0.14, 0.14])
        pdf.savefig(fig); plt.close(fig)

        # 3. Calibration hay đồng bộ
        fig = slide(pdf, 3, "Calibration hay đồng bộ?", "So xe đỗ với xe chạy trên cùng camera · 0,5° ≈ 9 px ở tâm ảnh (fx = 1000)")
        table(fig, ["Sequence", "Camera", "Kết luận", "Từ frame", "Mã gốc", "Quyết định"], calib_sync_rows(d["qc6"]),
              box=(0.04, 0.6, 0.92, 0.24))
        if d["sync"]:
            fig.text(0.04, 0.55, "Xe đỗ và xe chạy, trung vị px (check_report.md):", fontsize=12, weight="bold", color=navy)
            body = "\n".join("\n".join(textwrap.wrap("• " + b, 150, subsequent_indent="   ")) for b in d["sync"])
            fig.text(0.04, 0.51, body, fontsize=11, va="top", linespacing=1.5)
        else:
            note(fig, "check_report.md: chưa có số px xe đỗ / xe chạy", y=0.5, color=amber)
        note(fig, "Calibration: xe đỗ và xe chạy lệch như nhau, bước nhảy từ một frame rồi giữ. "
                  "Đồng bộ: xe đỗ khớp, xe chạy lệch tăng theo tốc độ.", y=0.08, color=grey)
        pdf.savefig(fig); plt.close(fig)

        # 4. Sequence 05
        fig = slide(pdf, 4, "Sequence 05 (hold-out), chạy một lần sau lock-d27", "ket-qua/flags_holdout.csv")
        ho = d["holdout"]
        if ho is None:
            table(fig, ["Luật"], [])
        else:
            by = OrderedDict()
            for f in ho:
                key = (f.get("rule", "?"), f.get("cam") or "-", f.get("track_id") or "-")
                e = by.setdefault(key, {"n": 0, "lo": None, "hi": None, "seen": 0, "ok": 0})
                e["n"] += 1
                for k, fn in (("lo", min), ("hi", max)):
                    v = f.get("frame_from" if k == "lo" else "frame_to") or f.get("frame_from")
                    if v and v.isdigit():
                        e[k] = int(v) if e[k] is None else fn(e[k], int(v))
                e["seen"] += f.get("checked") == "yes"
                e["ok"] += f.get("correct") == "yes"
            rows = [[r, c, t, e["n"], f"{e['lo']}–{e['hi']}" if e["lo"] is not None else "-",
                     f"{e['ok']}/{e['seen']}" if e["seen"] else "chưa xem"] for (r, c, t), e in by.items()]
            table(fig, ["Luật", "Camera", "Track", "Số cờ", "Frame", "Đúng/đã xem"], rows[:12],
                  box=(0.04, 0.14, 0.92, 0.68))
            note(fig, f"Tổng {len(ho)} cờ" + (f" · hiện 12/{len(rows)} nhóm" if len(rows) > 12 else ""), y=0.08)
        pdf.savefig(fig); plt.close(fig)

        # 5. Quyết định và điều kiện
        fig = slide(pdf, 5, "Quyết định bàn giao theo đơn vị nhỏ nhất", "ket-qua/decision.md · qc6.csv")
        header, rows = d["decision"]
        if not rows and d["qc6"]:
            header = ["Sequence", "Camera", "Quyết định", "Mã gốc", "Điều kiện"]
            rows = [[r["seq"], r["cam"], r["verdict"], r["main_root_cause"], r["condition"]] for r in d["qc6"]]
        n = len(header or [])
        widths = [0.11, 0.17, 0.11, 0.33, 0.28] if n == 5 else None
        table(fig, header or [], rows[:12], box=(0.04, 0.13, 0.92, 0.71), widths=widths, font=10, maxlen=170)
        a = d["audit"]
        note(fig, f"Lượt mở ảnh đã dùng: {len(a)}/{BUDGET}" if a is not None else "audit_log.csv: chưa có", y=0.07)
        pdf.savefig(fig); plt.close(fig)
    return path


# ---------------------------------------------------------------- group_report

def report_sections(d):
    """Phần số liệu của group_report. Thiếu tệp thì để '...' cho labkit báo."""
    out = []
    a = d["audit"]
    used = f"{len(a)} / {BUDGET}" if a else "..."
    per_seq = Counter(seq_key(r["seq"]) for r in a or [])
    out += ["## 2. Tóm tắt ngưỡng và kết quả kiểm định", "",
            "- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml`",
            "- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md`",
            f"- Quỹ lượt mở ảnh đã dùng: `{used}` lượt (chi tiết trong `ket-qua/audit_log.csv`)"]
    if per_seq:
        out.append("- Theo sequence: " + ", ".join(f"seq{s} {n}" for s, n in sorted(per_seq.items())))
    out.append("")
    if d["has_flags"]:
        out += ["Precision trên seq01–04 (cờ seq05 hold-out tính riêng ở mục 3):", ""]
        out += ["| Luật | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) |", "| --- | ---: | ---: | ---: | ---: | --- |"]
        for r, c in precision_table(d["flags"]).items():
            out.append(f"| {r} | {c['flags']} | {c['seen']} | {c['ok']} | {c['bad']} | "
                       f"{str(c['ok']) + '/' + str(c['seen']) if c['seen'] else 'chưa xem'} |")
    else:
        out.append("...")
    out.append("")
    out += ["Tách calibration và đồng bộ (trung vị px xe đỗ / xe chạy, từ `check_report.md`):", ""]
    out += [f"- {b}" for b in d["sync"]] or ["..."]
    out.append("")

    out += ["## 3. Kết quả sequence kiểm tra (sequence 05)", "",
            "Tóm tắt cờ phát hiện trong `ket-qua/flags_holdout.csv` sau tag `lock-d27`:", ""]
    ho = d["holdout"]
    if ho is None:
        out.append("...")
    else:
        rules = Counter(f.get("rule", "?") for f in ho)
        seen = sum(f.get("checked") == "yes" for f in ho)
        ok = sum(f.get("correct") == "yes" for f in ho)
        out.append(f"- Tổng {len(ho)} cờ: " + ", ".join(f"`{r}` {n}" for r, n in rules.items()) if ho else "- Không có cờ nào.")
        out.append(f"- Đã mở ảnh xác nhận: {ok}/{seen} đúng" if seen else "- Chưa mở ảnh xác nhận cờ nào (chưa kiểm).")
    out.append("")

    out += ["## 4. Quyết định bàn giao và điều kiện", "",
            "Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):", ""]
    qc6 = d["qc6"]
    header, rows = d["decision"]
    if not qc6 and not rows:
        out.append("...")
    if qc6:
        verdicts = Counter(r["verdict"] for r in qc6)
        out.append(f"- Phiếu QC 6: {len(qc6)} camera × sequence: " + ", ".join(f"{v} {n}" for v, n in verdicts.items()))
    if rows:
        # bảng của decision.md: đã theo đơn vị nhỏ nhất (camera từ frame F, track, đoạn)
        out += [f"- `decision.md`: {len(rows)} đơn vị", "", "| " + " | ".join(header) + " |",
                "| " + " | ".join("---" for _ in header) + " |"]
        out += ["| " + " | ".join(c or "–" for c in r) + " |" for r in rows]
    elif qc6:
        out += ["", "| Sequence | Camera | Quyết định | Mã gốc | Điều kiện |", "| --- | --- | --- | --- | --- |"]
        for r in qc6:
            out.append(f"| {r['seq']} | {r['cam']} | {r['verdict']} | {r['main_root_cause'] or '-'} | {r['condition'] or '-'} |")
    out.append("")
    return "\n".join(out)


def build_report(d, path):
    txt = path.read_text(encoding="utf-8")
    if AUTO_BEGIN not in txt or AUTO_END not in txt:
        sys.exit(f"{path}: thiếu cặp đánh dấu {AUTO_BEGIN} … {AUTO_END}")
    head, rest = txt.split(AUTO_BEGIN, 1)
    _, tail = rest.split(AUTO_END, 1)
    path.write_text(f"{head}{AUTO_BEGIN}\n\n{report_sections(d)}\n{AUTO_END}{tail}", encoding="utf-8")
    return path


def main():
    global OUT
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--only", choices=("pdf", "report"))
    p.add_argument("--in-dir", type=Path, default=OUT, help="thư mục hồ sơ (mặc định ket-qua/)")
    p.add_argument("--pdf", type=Path, help="mặc định <in-dir>/present.pdf")
    p.add_argument("--report", type=Path, default=REPORT)
    args = p.parse_args()
    OUT = args.in_dir
    args.pdf = args.pdf or OUT / "present.pdf"
    d = load()
    missing = [n for n, v in (("thresholds.yaml", d["thresholds"]), ("flags_0N.csv", d["has_flags"]),
                              ("audit_log.csv", d["audit"]), ("flags_holdout.csv", d["holdout"]),
                              ("qc6.csv", d["qc6"]), ("decision.md", d["decision"][1])) if not v]
    if missing:
        print("Chưa có hoặc còn trống: " + ", ".join(missing), file=sys.stderr)
    if args.only != "report":
        print(f"-> {build_pdf(d, args.pdf)}")
    if args.only != "pdf":
        print(f"-> {build_report(d, args.report)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
