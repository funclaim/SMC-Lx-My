# === [BẮT ĐẦU audit_report.py - PHẦN 1 - TỔNG: 72 DÒNG] - Nối tiếp ngay sau: Đầu file audit_report.py ===
import os
import re
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd


def _parse_md_tables(filepath: str) -> List[pd.DataFrame]:
    """Doc toan bo file Markdown va trich xuat tat ca cac bang du lieu thanh danh sach DataFrame."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Khong tim thay file bao cao: {filepath}")
    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip().startswith("|")]
    tables, cur_rows = [], []
    for line in lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.match(r"^:?-{3,}:?$", c) for c in cells):
            continue
        if cells and cells[0] in ("STT", "Năm", "Phương pháp", "entry_mode") and cur_rows:
            tables.append(pd.DataFrame(cur_rows[1:], columns=cur_rows[0]))
            cur_rows = []
        cur_rows.append(cells)
    if len(cur_rows) >= 2:
        tables.append(pd.DataFrame(cur_rows[1:], columns=cur_rows[0]))
    return tables


def _to_float(val: str) -> float:
    """Chuyen chuoi so (co ky hieu $, %, R, +) thanh float an toan."""
    clean = re.sub(r"[^0-9.\-]", "", str(val))
    try:
        return float(clean) if clean not in ("", "-", ".") else 0.0
    except ValueError:
        return 0.0


def analyze_overfitting_and_live_score(df_m: pd.DataFrame, df_year: pd.DataFrame, df_method: pd.DataFrame, total_missed: int) -> Tuple[Dict, List[Dict]]:
    """Cham diem he thong thang 100, kiem tra chong overfitting va uoc tinh ty le dat khi chay thuc te."""
    n_trades = len(df_m)
    if n_trades == 0:
        return {"total_score": 0, "live_prob": 0.0, "verdict": "KHONG DAT (0 lenh khop)"}, []

    rrs = df_m["RR"].apply(_to_float).to_numpy()
    pnls = df_m["PnL"].apply(_to_float).to_numpy()
    wins = (df_m["W/L"] == "WIN").to_numpy()
    winrate = float(np.mean(wins) * 100.0)
    exp_rr = float(np.mean(rrs))
    gross_win = float(np.sum(pnls[pnls > 0]))
    gross_loss = abs(float(np.sum(pnls[pnls < 0])))
    profit_factor = (gross_win / gross_loss) if gross_loss > 0 else 9.99

    # Tinh chuoi thua lien tiep dai nhat (Max Consecutive Losses)
    max_loss_streak, cur_streak = 0, 0
    for w in wins:
        cur_streak = 0 if w else cur_streak + 1
        max_loss_streak = max(max_loss_streak, cur_streak)

    # Kiem tra chong Overfitting 1: On dinh qua cac nam (OOS)
    yr_only = df_year[~df_year["Năm"].str.contains("TỔNG", na=False)] if not df_year.empty else pd.DataFrame()
    pos_years = sum(1 for _, r in yr_only.iterrows() if _to_float(r.get("Tổng RR", "0")) > 0)
    total_years = max(1, len(yr_only))
    score_oos = round(25.0 * (pos_years / total_years), 1)

    # Kiem tra chong Overfitting 2: Loai bo 5% lenh thang lon nhat (Outlier Test)
    sorted_pnls = np.sort(pnls)
    cut_idx = max(1, int(n_trades * 0.95))
    pnl_no_outliers = float(np.sum(sorted_pnls[:cut_idx]))
    score_outlier = 20.0 if pnl_no_outliers > 0 else (10.0 if np.sum(pnls) > 0 else 0.0)

    # Kiem tra chong Overfitting 3: Da dang hoa phuong phap Entry
    pos_methods = sum(1 for _, r in df_method.iterrows() if _to_float(r.get("Tổng RR", "0")) > 0) if not df_method.empty else 0
    score_div = 15.0 if pos_methods >= 3 else (10.0 if pos_methods == 2 else 5.0)
# === [KẾT THÚC audit_report.py - PHẦN 1 - TỔNG: 72 DÒNG] - Phần tiếp theo là: PHẦN 2 (Chấm điểm Live Readiness & Xuất báo cáo audit_v11_evaluation.md) ===
# === [BẮT ĐẦU audit_report.py - PHẦN 2 - TỔNG: 72 DÒNG] - Nối tiếp ngay sau: score_div ===
    # Kiem tra chong Overfitting 4: Stress-test truot gia thuc te (-0.05R/lenh) & An toan tai khoan $5
    stressed_exp_rr = exp_rr - 0.05
    score_stress = 20.0 if stressed_exp_rr >= 0.15 else (12.0 if stressed_exp_rr > 0 else 0.0)
    ruin_capacity = int(5.0 / 0.05)  # 100 lenh thua lien tiep moi chay tai khoan $5
    score_risk = 20.0 if (max_loss_streak <= 20 and profit_factor >= 1.35) else (12.0 if max_loss_streak <= 35 else 5.0)

    total_score = round(score_oos + score_outlier + score_div + score_stress + score_risk, 1)
    fill_rate = (n_trades / max(1, n_trades + total_missed)) * 100.0
    # Uoc tinh xac suat thanh cong thuc te (ket hop diem he thong, OOS va ty le khop lenh)
    live_prob = round(min(95.0, max(5.0, total_score * 0.85 + (15.0 if fill_rate >= 15.0 else fill_rate))), 1)
    verdict = "SAN SANG CHAY THUC TE (LIVE)" if total_score >= 75 else ("CAN TINH CHINH THEM" if total_score >= 55 else "RUI RO CAO / NGHI NGO OVERFIT")

    checklist = [
        {"Hạng mục kiểm toán": "1. Ổn định đa năm (OOS)", "Kết quả đo lường": f"{pos_years}/{total_years} năm có lãi", "Điểm": f"{score_oos}/25", "Đánh giá": "ĐẠT" if pos_years == total_years else "CẢNH BÁO"},
        {"Hạng mục kiểm toán": "2. Chống lệ thuộc Outlier (Bỏ 5% top)", "Kết quả đo lường": f"PnL còn lại: ${pnl_no_outliers:+.4f}", "Điểm": f"{score_outlier}/20", "Đánh giá": "ĐẠT" if pnl_no_outliers > 0 else "KHÔNG ĐẠT"},
        {"Hạng mục kiểm toán": "3. Đa dạng hóa phương pháp Entry", "Kết quả đo lường": f"{pos_methods}/{len(df_method)} phương pháp dương", "Điểm": f"{score_div}/15", "Đánh giá": "ĐẠT" if pos_methods >= 3 else "TRUNG BÌNH"},
        {"Hạng mục kiểm toán": "4. Stress-Test trượt giá (-0.05R)", "Kết quả đo lường": f"Kỳ vọng sau trượt: {stressed_exp_rr:+.2f}R", "Điểm": f"{score_stress}/20", "Đánh giá": "ĐẠT" if stressed_exp_rr > 0 else "KHÔNG ĐẠT"},
        {"Hạng mục kiểm toán": "5. An toàn chuỗi thua ($5 / $0.05)", "Kết quả đo lường": f"Max thua liên tiếp: {max_loss_streak}/{ruin_capacity}", "Điểm": f"{score_risk}/20", "Đánh giá": "ĐẠT" if max_loss_streak <= 20 else "CẢNH BÁO"},
    ]
    summary = {"n_trades": n_trades, "total_missed": total_missed, "fill_rate": round(fill_rate, 2), "winrate": round(winrate, 2), "exp_rr": round(exp_rr, 2), "profit_factor": round(profit_factor, 2), "net_pnl": round(float(np.sum(pnls)), 4), "max_loss_streak": max_loss_streak, "total_score": total_score, "live_prob": live_prob, "verdict": verdict}
    return summary, checklist


def run_audit(matched_path: str = "sniper_v11_matched.md", missed_path: str = "sniper_v11_missed.md", out_path: str = "audit_v11_evaluation.md") -> None:
    """Doc toan bo 2 file bao cao .md, cham diem, kiem tra overfitting va xuat bao cao kiem toan."""
    m_tables = _parse_md_tables(matched_path)
    miss_tables = _parse_md_tables(missed_path)
    df_matched = m_tables[0] if len(m_tables) >= 1 else pd.DataFrame()
    df_year = m_tables[1] if len(m_tables) >= 2 else pd.DataFrame()
    df_method = m_tables[2] if len(m_tables) >= 3 else pd.DataFrame()
    df_missed = miss_tables[0] if len(miss_tables) >= 1 else pd.DataFrame()
    df_why = miss_tables[1] if len(miss_tables) >= 2 else pd.DataFrame()

    summary, checklist = analyze_overfitting_and_live_score(df_matched, df_year, df_method, len(df_missed))
    cols = list(checklist[0].keys()) if checklist else []
    md_tbl = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"] + ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in checklist] if checklist else ["_Khong co du lieu._"]
    top_miss = df_why.sort_values(by="Số lệnh Miss", key=lambda s: s.astype(int), ascending=False).head(5).to_dict("records") if not df_why.empty else []
    miss_notes = [f"- `{r.get('entry_mode', '')}` bị chặn bởi **`{r.get('skip_reason', '')}`**: `{r.get('Số lệnh Miss', 0)}` lệnh" for r in top_miss]

    report = [
        "# BÁO CÁO KIỂM TOÁN HỆ THỐNG & ĐÁNH GIÁ CHẠY THỰC TẾ (GATE VIP 0)", "",
        f"## 1. Kết luận Tổng quan: **{summary.get('verdict')}**",
        f"- **Tổng điểm hệ thống:** **`{summary.get('total_score')}/100 điểm`**",
        f"- **Ước tính tỷ lệ đạt khi chạy thực tế (Live Readiness):** **`{summary.get('live_prob')}%`**",
        f"- **Chỉ số cốt lõi:** Khớp `{summary.get('n_trades')}` lệnh | Bỏ lỡ `{summary.get('total_missed')}` lệnh (Tỷ lệ khớp `{summary.get('fill_rate')}%`) | Winrate `{summary.get('winrate')}%` | Kỳ vọng `{summary.get('exp_rr'):+.2f}R` | Profit Factor `{summary.get('profit_factor')}` | Lãi ròng `${summary.get('net_pnl'):+.4f}`", "",
        "## 2. Bảng Chấm Điểm & Kiểm Toán Chống Overfitting", "", *md_tbl, "",
        "## 3. Phân tích Nút thắt Bỏ lỡ Lệnh (Top 5 nguyên nhân Miss)", "", *(miss_notes if miss_notes else ["- Không có lệnh bỏ lỡ."]),
    ]
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print(f"[AUDIT DONE] Diem: {summary.get('total_score')}/100 | Ty le dat thuc te: {summary.get('live_prob')}% | File: {out_path}")


if __name__ == "__main__":
    run_audit()
# === [KẾT THÚC audit_report.py - PHẦN 2 - TỔNG: 72 DÒNG] - KẾT THÚC TOÀN BỘ FILE audit_report.py ===
