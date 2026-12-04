from dataclasses import dataclass
import glob
import json
import os
import time
from typing import Dict, List, Optional
import numpy as np
import pandas as pd


@dataclass
class SwingPoint:
    index: int
    timestamp: str
    price: float
    kind: str


@dataclass
class OrderBlock:
    direction: str
    ob_index: int
    ob_timestamp: str
    low: float
    high: float
    fvg_low: float
    fvg_high: float
    mitigated: bool = False


class MarketStructureAnalyzer:
    """Duyet cau truc thi truong HTF 4H tu Trai -> Phai (nen cu -> nen hien tai)."""
    def __init__(self, df: pd.DataFrame):
        self.df = df.reset_index(drop=True)
        self.n = len(self.df)
        self.opens = self.df["open"].to_numpy(dtype=np.float64)
        self.highs = self.df["high"].to_numpy(dtype=np.float64)
        self.lows = self.df["low"].to_numpy(dtype=np.float64)
        self.closes = self.df["close"].to_numpy(dtype=np.float64)
        ts_col = "timestamp" if "timestamp" in self.df.columns else ("time" if "time" in self.df.columns else None)
        self.timestamps = self.df[ts_col].astype(str).to_numpy() if ts_col else np.arange(self.n).astype(str)
        self.trend: str = "RANGING"
        self.has_bos: bool = False
        self.idm_swept: bool = False
        self.confirmed_high: Optional[SwingPoint] = None
        self.confirmed_low: Optional[SwingPoint] = None
        self.idm_high: Optional[SwingPoint] = None
        self.idm_low: Optional[SwingPoint] = None
        self.active_poi: Optional[OrderBlock] = None

    def _find_extreme_ob(self, direction: str, start_idx: int, end_idx: int) -> Optional[OrderBlock]:
        lo_i = max(0, start_idx)
        hi_i = min(self.n - 3, end_idx)
        if direction == "BULLISH":
            for k in range(lo_i, hi_i + 1):
                if self.lows[k + 2] > self.highs[k]:
                    ob_i = k
                    for j in range(k, max(-1, k - 3), -1):
                        if self.closes[j] < self.opens[j]:
                            ob_i = j
                            break
                    return OrderBlock(
                        "BULLISH", ob_i, self.timestamps[ob_i],
                        float(self.lows[ob_i]), float(self.highs[ob_i]),
                        float(self.highs[k]), float(self.lows[k + 2])
                    )
        else:
            for k in range(lo_i, hi_i + 1):
                if self.highs[k + 2] < self.lows[k]:
                    ob_i = k
                    for j in range(k, max(-1, k - 3), -1):
                        if self.closes[j] > self.opens[j]:
                            ob_i = j
                            break
                    return OrderBlock(
                        "BEARISH", ob_i, self.timestamps[ob_i],
                        float(self.lows[ob_i]), float(self.highs[ob_i]),
                        float(self.highs[k + 2]), float(self.lows[k])
                    )
        return None

    def _check_htf_fvg_wick_rejection(self) -> Optional[Dict]:
        """Kiem tra nen HTF da dong cua gan nhat hoi ve FVG 4H va rut rau > 60%."""
        if not self.active_poi or self.active_poi.mitigated or self.n < 2:
            return None
        last_i = self.n - 1
        o, h, l, c = self.opens[last_i], self.highs[last_i], self.lows[last_i], self.closes[last_i]
        rng = h - l
        if rng <= 0:
            return None
        if self.active_poi.direction == "BULLISH":
            wick_ratio = (min(o, c) - l) / rng
            if (l <= self.active_poi.fvg_high) and (l >= self.active_poi.low) and wick_ratio > 0.60:
                return {"direction": "BULLISH", "wick_ratio": round(wick_ratio, 3), "bar_time": self.timestamps[last_i]}
        else:
            wick_ratio = (h - max(o, c)) / rng
            if (h >= self.active_poi.fvg_low) and (h <= self.active_poi.high) and wick_ratio > 0.60:
                return {"direction": "BEARISH", "wick_ratio": round(wick_ratio, 3), "bar_time": self.timestamps[last_i]}
        return None

    def analyze(self) -> Dict:
        if self.n < 15:
            return {"TREND": "RANGING", "HAS_BOS": False, "IDM_SWEPT": False}
        init_hi_i = int(np.argmax(self.highs[:10]))
        init_lo_i = int(np.argmin(self.lows[:10]))
        self.confirmed_high = SwingPoint(init_hi_i, self.timestamps[init_hi_i], float(self.highs[init_hi_i]), "HIGH")
        self.confirmed_low = SwingPoint(init_lo_i, self.timestamps[init_lo_i], float(self.lows[init_lo_i]), "LOW")
        cand_hi, cand_lo = self.confirmed_high, self.confirmed_low
        leg_start_hi, leg_start_lo = init_hi_i, init_lo_i

        for i in range(10, self.n):
            h, l, c = self.highs[i], self.lows[i], self.closes[i]
            if h >= cand_hi.price:
                cand_hi = SwingPoint(i, self.timestamps[i], float(h), "HIGH")
                if i > 10:
                    self.idm_low = SwingPoint(i - 1, self.timestamps[i - 1], float(self.lows[i - 1]), "IDM_LOW")
            if l <= cand_lo.price:
                cand_lo = SwingPoint(i, self.timestamps[i], float(l), "LOW")
                if i > 10:
                    self.idm_high = SwingPoint(i - 1, self.timestamps[i - 1], float(self.highs[i - 1]), "IDM_HIGH")
            if self.idm_low and cand_hi.index > self.confirmed_high.index and l < self.idm_low.price:
                self.confirmed_high = cand_hi
                self.idm_swept = True
            if self.idm_high and cand_lo.index > self.confirmed_low.index and h > self.idm_high.price:
                self.confirmed_low = cand_lo
                self.idm_swept = True
            if self.confirmed_high and c > self.confirmed_high.price:
                self.trend, self.has_bos, self.idm_swept = "BULLISH", True, False
                self.active_poi = self._find_extreme_ob("BULLISH", leg_start_lo, i - 2)
                leg_start_lo = cand_lo.index
                self.confirmed_high = SwingPoint(i, self.timestamps[i], float(h), "HIGH")
                cand_hi = self.confirmed_high
            elif self.confirmed_low and c < self.confirmed_low.price:
                self.trend, self.has_bos, self.idm_swept = "BEARISH", True, False
                self.active_poi = self._find_extreme_ob("BEARISH", leg_start_hi, i - 2)
                leg_start_hi = cand_hi.index
                self.confirmed_low = SwingPoint(i, self.timestamps[i], float(l), "LOW")
                cand_lo = self.confirmed_low
            if self.active_poi and not self.active_poi.mitigated:
                if (self.active_poi.direction == "BULLISH" and l < self.active_poi.low) or (self.active_poi.direction == "BEARISH" and h > self.active_poi.high):
                    self.active_poi.mitigated = True

        poi_dict = None
        if self.active_poi and not self.active_poi.mitigated:
            poi_dict = {"direction": self.active_poi.direction, "ob_timestamp": self.active_poi.ob_timestamp, "low": self.active_poi.low, "high": self.active_poi.high, "fvg_low": self.active_poi.fvg_low, "fvg_high": self.active_poi.fvg_high}
        return {"TREND": self.trend, "HAS_BOS": self.has_bos, "IDM_SWEPT": self.idm_swept, "HTF_FVG_REJECTION": self._check_htf_fvg_wick_rejection(), "SWING_HIGH": {"price": self.confirmed_high.price, "timestamp": self.confirmed_high.timestamp} if self.confirmed_high else None, "SWING_LOW": {"price": self.confirmed_low.price, "timestamp": self.confirmed_low.timestamp} if self.confirmed_low else None, "ACTIVE_POI": poi_dict}
@dataclass
class SniperConfig:
    pip_size: float = 0.0001
    sl_buffer_pips: float = 1.5
    tp2_frontrun_pips: float = 3.0
    min_tp1_rr: float = 2.0
    min_tp2_rr: float = 3.0
    min_sl_atr_mult: float = 0.8
    be_trigger_r: float = 1.6
    be_lock_r: float = 0.50
    trail_start_r: float = 3.0


class SniperEngine:
    def __init__(self, config: Optional[SniperConfig] = None):
        self.config = config or SniperConfig()

    def _find_ob_candle(self, direction: str, fvg_start: int, opens, closes) -> int:
        for j in range(fvg_start, max(-1, fvg_start - 3), -1):
            if (direction == "BULLISH" and closes[j] < opens[j]) or (direction == "BEARISH" and closes[j] > opens[j]):
                return j
        return fvg_start

    def _get_atr(self, m15_df: pd.DataFrame) -> float:
        if "atr" in m15_df.columns and len(m15_df["atr"].dropna()) > 0:
            return float(m15_df["atr"].dropna().iloc[-1])
        tail = m15_df.tail(14)
        return float((tail["high"] - tail["low"]).mean())

    def _score_setup(self, htf_res: Dict, trend: str, entry: float, risk: float, tp2: float, sig: Dict, atr: float, entry_mode: str) -> int:
        score = 0
        rr_est = abs(tp2 - entry) / risk if risk > 0 else 0.0
        if rr_est >= self.config.min_tp1_rr:
            score += 10 if rr_est >= 6.0 else max(0, 10 - int(np.ceil(6.0 - rr_est)) * 2)
        score += 25 if "V2_OB_LIMIT" in entry_mode else (22 if "CHOCH_IDM_OB" in entry_mode else 20)
        if htf_res.get("IDM_SWEPT"):
            score += 10
        if sig.get("ob_time"):
            score += 20
        score += 15 if (atr > 0 and float(sig.get("fvg_gap", 0.0)) >= 0.3 * atr) else 8
        sh = htf_res.get("SWING_HIGH") or htf_res.get("last_swing_high")
        sl = htf_res.get("SWING_LOW") or htf_res.get("last_swing_low")
        if isinstance(sh, dict) and isinstance(sl, dict) and (float(sh["price"]) - float(sl["price"])) > 0:
            span = float(sh["price"]) - float(sl["price"])
            pos = (entry - float(sl["price"])) / span if trend == "BULLISH" else (float(sh["price"]) - entry) / span
            score += 15 if pos <= 0.30 else (8 if pos <= 0.50 else 0)
        score += 10 if float(sig.get("choch_body_ratio", 0.0)) >= 0.50 else 4
        return min(100, score)

    def _build_breaker_retest_setup(self, htf_res: Dict, m15_df: pd.DataFrame, ltf_tf: str, atr: float) -> Optional[Dict]:
        """Mode bu cho V2_OB_LIMIT: Bat nhip retest vung Flip/Breaker khi song day manh khong hoi sau ve OB."""
        trend = htf_res.get("TREND") or htf_res.get("trend")
        n = len(m15_df)
        opens, highs = m15_df["open"].to_numpy(dtype=np.float64), m15_df["high"].to_numpy(dtype=np.float64)
        lows, closes = m15_df["low"].to_numpy(dtype=np.float64), m15_df["close"].to_numpy(dtype=np.float64)
        ts_col = "timestamp" if "timestamp" in m15_df.columns else ("time" if "time" in m15_df.columns else None)
        ts_arr = m15_df[ts_col].astype(str).to_numpy() if ts_col else np.arange(n).astype(str)
        pip = self.config.pip_size
        buf, frontrun = self.config.sl_buffer_pips * pip, self.config.tp2_frontrun_pips * pip
        min_sl_dist = max(5 * pip, atr * self.config.min_sl_atr_mult)
        swing_lb = 8
        is_buy = (trend == "BULLISH")

        for i in range(n - 1, 6, -1):
            w_start = max(2, i - swing_lb)
            loc_idx = w_start + (int(np.argmax(highs[w_start:i])) if is_buy else int(np.argmin(lows[w_start:i])))
            rng = max(1e-9, float(highs[i] - lows[i]))
            body_ratio = abs(float(closes[i] - opens[i])) / rng
            if body_ratio < 0.60:
                continue
            if is_buy and not (closes[i] > highs[loc_idx] and i >= 2 and lows[i] > highs[i - 2]):
                continue
            if not is_buy and not (closes[i] < lows[loc_idx] and i >= 2 and highs[i] < lows[i - 2]):
                continue

            entry = float(highs[loc_idx]) if is_buy else float(lows[loc_idx])
            if i < n - 1:
                if is_buy and float(np.min(lows[i + 1 : n])) <= entry:
                    continue
                if not is_buy and float(np.max(highs[i + 1 : n])) >= entry:
                    continue

            brk_low = float(np.min(lows[max(0, i - 2) : i + 1]))
            brk_high = float(np.max(highs[max(0, i - 2) : i + 1]))
            sl = min(brk_low - buf, entry - min_sl_dist) if is_buy else max(brk_high + buf, entry + min_sl_dist)
            risk = abs(entry - sl)
            if risk <= 0:
                continue
            tp1 = (float(np.max(highs[i:n])) - frontrun) if is_buy else (float(np.min(lows[i:n])) + frontrun)
            tp1_rr = ((tp1 - entry) if is_buy else (entry - tp1)) / risk
            if tp1_rr < self.config.min_tp1_rr:
                continue
            htf_pt = htf_res.get("SWING_HIGH" if is_buy else "SWING_LOW")
            htf_tp2 = (float(htf_pt["price"]) + (-frontrun if is_buy else frontrun)) if isinstance(htf_pt, dict) else (tp1 + (risk if is_buy else -risk))
            tp2 = max(htf_tp2, tp1) if is_buy else min(htf_tp2, tp1)
            if ((tp2 - entry) if is_buy else (entry - tp2)) / risk < self.config.min_tp2_rr:
                continue

            fvg_gap = float(lows[i] - highs[i - 2]) if is_buy else float(lows[i - 2] - highs[i])
            sig = {"ob_time": ts_arr[loc_idx], "fvg_gap": fvg_gap, "choch_body_ratio": body_ratio}
            score = min(100, self._score_setup(htf_res, trend, entry, risk, tp2, sig, atr, "BREAKER_OB_RETEST"))
            return {"setup_type": f"SNIPER_{ltf_tf.upper()}", "entry_mode": "BREAKER_OB_RETEST", "ltf_tf": ltf_tf, "setup_score": score, "ob_time": ts_arr[loc_idx], "ltf_swing_time": ts_arr[loc_idx], "direction": "BUY" if is_buy else "SELL", "entry": round(entry, 6), "sl": round(sl, 6), "tp1": round(tp1, 6), "tp2": round(tp2, 6), "tp1_rr": round(tp1_rr, 2), "ob_low": float(sl), "ob_high": float(entry)}
        return None
    def build_sniper_sweep_setup(self, htf_res: Dict, m15_df: pd.DataFrame, min_choch_offset: int = 1, ltf_tf: str = "15m", htf_fvg_rejection_mode: bool = False) -> Optional[Dict]:
        trend = htf_res.get("TREND") or htf_res.get("trend")
        if trend not in ("BULLISH", "BEARISH") or len(m15_df) < 12:
            return None
        n = len(m15_df)
        opens, highs = m15_df["open"].to_numpy(dtype=np.float64), m15_df["high"].to_numpy(dtype=np.float64)
        lows, closes = m15_df["low"].to_numpy(dtype=np.float64), m15_df["close"].to_numpy(dtype=np.float64)
        ts_col = "timestamp" if "timestamp" in m15_df.columns else ("time" if "time" in m15_df.columns else None)
        ts_arr = m15_df[ts_col].astype(str).to_numpy() if ts_col else np.arange(n).astype(str)
        pip = self.config.pip_size
        buf, frontrun = self.config.sl_buffer_pips * pip, self.config.tp2_frontrun_pips * pip
        atr = self._get_atr(m15_df)
        min_sl_dist = max(5 * pip, atr * self.config.min_sl_atr_mult)
        swing_lb, liq_lb = 8, 12
        is_buy = (trend == "BULLISH")

        for i in range(n - 1, max(6, min_choch_offset) - 1, -1):
            w_start = max(2, i - swing_lb)
            loc_idx = w_start + (int(np.argmax(highs[w_start:i])) if is_buy else int(np.argmin(lows[w_start:i])))
            if is_buy and not (highs[i] > highs[loc_idx] and closes[i] > highs[loc_idx]):
                continue
            if not is_buy and not (lows[i] < lows[loc_idx] and closes[i] < lows[loc_idx]):
                continue

            for k in range(i - 2, max(0, loc_idx - 4), -1):
                if k + 2 >= n:
                    continue
                if not ((lows[k + 2] > highs[k]) if is_buy else (highs[k + 2] < lows[k])):
                    continue
                ob_i = self._find_ob_candle(trend, k, opens, closes)
                if ob_i > loc_idx or max(1, ob_i - 1) <= max(0, ob_i - liq_lb):
                    continue
                p_start, p_end = max(0, ob_i - liq_lb), max(1, ob_i - 1)
                if is_buy:
                    sweep_ext = float(np.min(lows[max(0, ob_i - 1) : min(n, ob_i + 2)]))
                    if sweep_ext >= float(np.min(lows[p_start:p_end])):
                        continue
                    fvg_gap = float(lows[k + 2] - highs[k])
                    entry = float(highs[ob_i])
                else:
                    sweep_ext = float(np.max(highs[max(0, ob_i - 1) : min(n, ob_i + 2)]))
                    if sweep_ext <= float(np.max(highs[p_start:p_end])):
                        continue
                    fvg_gap = float(lows[k] - highs[k + 2])
                    entry = float(lows[ob_i])

                has_post_idm = False
                if i < n - 2:
                    has_post_idm = (float(np.min(lows[i + 1 : n])) < float(lows[i])) if is_buy else (float(np.max(highs[i + 1 : n])) > float(highs[i]))
                entry_mode = "CHOCH_IDM_OB" if has_post_idm else "V2_OB_LIMIT"
                if htf_fvg_rejection_mode:
                    entry_mode = f"HTF_REJ_{entry_mode}"
                if i < n - 1:
                    if (is_buy and float(np.min(lows[i + 1 : n])) <= entry) or (not is_buy and float(np.max(highs[i + 1 : n])) >= entry):
                        continue

                sl = min(sweep_ext - buf, entry - min_sl_dist) if is_buy else max(sweep_ext + buf, entry + min_sl_dist)
                risk = abs(entry - sl)
                if risk <= 0:
                    continue
                tp1 = (float(np.max(highs[i:n])) - frontrun) if is_buy else (float(np.min(lows[i:n])) + frontrun)
                tp1_rr = ((tp1 - entry) if is_buy else (entry - tp1)) / risk
                if tp1_rr < self.config.min_tp1_rr:
                    continue
                htf_pt = htf_res.get("SWING_HIGH" if is_buy else "SWING_LOW")
                htf_tp2 = (float(htf_pt["price"]) + (-frontrun if is_buy else frontrun)) if isinstance(htf_pt, dict) else (tp1 + (risk if is_buy else -risk))
                tp2 = max(htf_tp2, tp1) if is_buy else min(htf_tp2, tp1)
                if ((tp2 - entry) if is_buy else (entry - tp2)) / risk < self.config.min_tp2_rr:
                    continue

                sig = {"ob_time": ts_arr[ob_i], "fvg_gap": fvg_gap, "choch_body_ratio": abs(float(closes[i] - opens[i])) / max(1e-9, float(highs[i] - lows[i]))}
                score = min(100, self._score_setup(htf_res, trend, entry, risk, tp2, sig, atr, entry_mode))
                return {"setup_type": f"SNIPER_{ltf_tf.upper()}", "entry_mode": entry_mode, "ltf_tf": ltf_tf, "setup_score": score, "ob_time": ts_arr[ob_i], "ltf_swing_time": ts_arr[loc_idx], "direction": "BUY" if is_buy else "SELL", "entry": round(entry, 6), "sl": round(sl, 6), "tp1": round(tp1, 6), "tp2": round(tp2, 6), "tp1_rr": round(tp1_rr, 2), "ob_low": float(sweep_ext if is_buy else entry), "ob_high": float(entry if is_buy else sweep_ext)}

        if not htf_fvg_rejection_mode:
            return self._build_breaker_retest_setup(htf_res, m15_df, ltf_tf, atr)
        return None
    def execute_and_manage(self, setup: Dict, future_m15_df: pd.DataFrame) -> Optional[Dict]:
        n = len(future_m15_df)
        if n == 0:
            return None

        highs = future_m15_df["high"].to_numpy(dtype=np.float64)
        lows = future_m15_df["low"].to_numpy(dtype=np.float64)
        closes = future_m15_df["close"].to_numpy(dtype=np.float64)

        side = setup["direction"]
        entry, sl, tp2 = float(setup["entry"]), float(setup["sl"]), float(setup["tp2"])
        risk_dist = abs(entry - sl)
        if risk_dist <= 0:
            return None

        pip = self.config.pip_size
        filled = False
        locked_r = -1.0
        cur_sl = sl
        fill_offset = -1
        exit_tag = "SL"

        for j in range(min(n, 288)):
            h, l, c = highs[j], lows[j], closes[j]
            if not filled:
                if j > 48:
                    return {"status": "EXPIRED", "bars_held": j}
                if l <= entry <= h:
                    filled = True
                    fill_offset = j
                continue

            if side == "BUY":
                if l <= cur_sl:
                    return {"status": "CLOSED", "exit_price": cur_sl, "exit_reason": exit_tag, "pnl_pips": (cur_sl - entry) / pip, "bars_held": j + 1, "fill_offset": fill_offset}
                cur_r = (h - entry) / risk_dist
                if cur_r >= self.config.be_trigger_r and locked_r < self.config.be_lock_r:
                    locked_r = self.config.be_lock_r
                    cur_sl = entry + locked_r * risk_dist
                    exit_tag = "BE_1.6R_SL"
                trail_step = float(int(cur_r - 2.0))
                if cur_r >= self.config.trail_start_r and trail_step > locked_r:
                    locked_r = trail_step
                    cur_sl = entry + locked_r * risk_dist
                    exit_tag = f"TRAIL_{int(locked_r)}R_SL"
                if h >= tp2:
                    return {"status": "CLOSED", "exit_price": tp2, "exit_reason": "TP2", "pnl_pips": (tp2 - entry) / pip, "bars_held": j + 1, "fill_offset": fill_offset}
                if locked_r >= 1.0 and j >= 3 and h > float(np.max(highs[j - 2 : j])) and c < float(np.min(lows[j - 2 : j])):
                    return {"status": "CLOSED", "exit_price": c, "exit_reason": "ACTIVE_CHOCH_EXIT", "pnl_pips": (c - entry) / pip, "bars_held": j + 1, "fill_offset": fill_offset}
            else:
                if h >= cur_sl:
                    return {"status": "CLOSED", "exit_price": cur_sl, "exit_reason": exit_tag, "pnl_pips": (entry - cur_sl) / pip, "bars_held": j + 1, "fill_offset": fill_offset}
                cur_r = (entry - l) / risk_dist
                if cur_r >= self.config.be_trigger_r and locked_r < self.config.be_lock_r:
                    locked_r = self.config.be_lock_r
                    cur_sl = entry - locked_r * risk_dist
                    exit_tag = "BE_1.6R_SL"
                trail_step = float(int(cur_r - 2.0))
                if cur_r >= self.config.trail_start_r and trail_step > locked_r:
                    locked_r = trail_step
                    cur_sl = entry - locked_r * risk_dist
                    exit_tag = f"TRAIL_{int(locked_r)}R_SL"
                if l <= tp2:
                    return {"status": "CLOSED", "exit_price": tp2, "exit_reason": "TP2", "pnl_pips": (entry - tp2) / pip, "bars_held": j + 1, "fill_offset": fill_offset}
                if locked_r >= 1.0 and j >= 3 and l < float(np.min(lows[j - 2 : j])) and c > float(np.max(highs[j - 2 : j])):
                    return {"status": "CLOSED", "exit_price": c, "exit_reason": "ACTIVE_CHOCH_EXIT", "pnl_pips": (entry - c) / pip, "bars_held": j + 1, "fill_offset": fill_offset}

        if filled:
            last_c = closes[min(n, 288) - 1]
            diff = (last_c - entry) if side == "BUY" else (entry - last_c)
            return {"status": "CLOSED", "exit_price": last_c, "exit_reason": "TIME_EXIT", "pnl_pips": diff / pip, "bars_held": min(n, 288), "fill_offset": fill_offset}
        return None


MIN_SETUP_SCORE = 66
SECONDARY_MIN_SCORE = 80
SECOND_WAVE_MIN_TP1_RR = 3.0
DEFAULT_SYMBOLS = ["OKX_BTCUSDT", "OKX_ETHUSDT", "OKX_SOLUSDT", "OKX_BNBUSDT"]


def load_symbols_from_file(filepath: str = "dscoin.txt") -> List[str]:
    if not os.path.exists(filepath):
        return list(DEFAULT_SYMBOLS)
    symbols: List[str] = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            raw = line.strip()
            if not raw or raw.startswith("#"):
                continue
            clean = raw.replace("/", "").replace("-", "").upper()
            if not clean.startswith("OKX_"):
                clean = f"OKX_{clean}"
            if clean not in symbols:
                symbols.append(clean)
    return symbols if symbols else list(DEFAULT_SYMBOLS)


def infer_pip_size(price: float) -> float:
    return 0.1 if price >= 1000 else (0.01 if price >= 10 else (0.001 if price >= 1 else 0.0001))


def get_dynamic_capital_rules(equity_usd: float) -> tuple:
    """Tra ve (margin_moi_lenh, so_lenh_toi_da) theo quy tac von bac $5."""
    if equity_usd < 1.0:
        return 0.0, 0
    if equity_usd < 5.0:
        max_slots = int(equity_usd // 1.0)
        if max_slots * 1.0 >= equity_usd:
            max_slots -= 1
        return 1.0, max(0, max_slots)
    margin_per_trade = min(5.0, float(int(equity_usd // 5.0)))
    return margin_per_trade, 5


def calc_fixed_margin_pnl(entry: float, sl: float, rr: float, margin_usd: float = 1.0, sl_risk_pct: float = 5.0, max_leverage: float = 20.0) -> Optional[Dict]:
    sl_pct = abs(entry - sl) / entry if entry > 0 else 0.0
    if sl_pct <= 0 or margin_usd <= 0:
        return None
    risk_1r_usd = margin_usd * (sl_risk_pct / 100.0)
    notional_usd = risk_1r_usd / sl_pct
    leverage = notional_usd / margin_usd
    if leverage > max_leverage:
        return None
    gross_pnl_usd = risk_1r_usd * rr
    fee_usd = notional_usd * 0.0007
    return {
        "margin_usd": round(margin_usd, 4), "risk_1r_usd": round(risk_1r_usd, 4),
        "notional_usd": round(notional_usd, 2), "leverage": round(leverage, 2),
        "gross_pnl_usd": round(gross_pnl_usd, 4), "fee_usd": round(fee_usd, 4),
        "net_pnl_usd": round(gross_pnl_usd - fee_usd, 4),
    }
def _mode_priority_rank(entry_mode: str) -> int:
    if "V2_OB_LIMIT" in entry_mode:
        return 0
    if "CHOCH_IDM_OB" in entry_mode:
        return 1
    return 2


def simulate_portfolio_and_capital(candidates: List[Dict], initial_capital: float = 5.0) -> tuple:
    valid = []
    for c in candidates:
        sc = int(c.get("setup_score", 0))
        mode = c.get("entry_mode", "V2_OB_LIMIT")
        min_req = MIN_SETUP_SCORE if "V2_OB_LIMIT" in mode else SECONDARY_MIN_SCORE
        if sc >= min_req:
            valid.append(c)

    valid.sort(key=lambda x: (x["signal_time"][:13], _mode_priority_rank(x.get("entry_mode", "")), -int(x.get("setup_score", 0)), x["signal_time"]))
    active_orders, used_ltf_waves, htf_wave_counts = [], set(), {}
    executed, missed_slot_trades = [], []
    eq, pk, max_dd_u, max_dd_p = initial_capital, initial_capital, 0.0, 0.0

    for cand in valid:
        sig_ts = pd.to_datetime(cand["signal_time"], utc=True)
        exit_ts = pd.to_datetime(cand.get("exit_time", cand["signal_time"]), utc=True)

        still_active = []
        for o in active_orders:
            if o["exit_ts"] <= sig_ts:
                eq = round(eq + o["net_pnl_usd"], 4)
                o["trade"]["balance_after_usd"] = eq
                executed.append(o["trade"])
                pk = max(pk, eq)
                max_dd_u = max(max_dd_u, pk - eq)
                max_dd_p = max(max_dd_p, ((pk - eq) / pk * 100.0) if pk > 0 else 0.0)
            else:
                still_active.append(o)
        active_orders = still_active

        if eq < 1.0:
            break

        margin_usd, max_slots = get_dynamic_capital_rules(eq)
        sizing = calc_fixed_margin_pnl(float(cand["entry"]), float(cand["sl"]), float(cand["rr"]), margin_usd if margin_usd > 0 else 1.0, 5.0, 20.0)
        if not sizing:
            continue

        ltf_id = f"{cand['symbol']}_{cand.get('ltf_tf', '15m')}_{cand['direction']}_{cand.get('ob_time', '')}"
        htf_id = f"{cand['symbol']}_{cand['direction']}_{round(float(cand['tp2']), 5)}"
        wave_cnt = htf_wave_counts.get(htf_id, 0)
        risk_dist = abs(float(cand["entry"]) - float(cand["sl"]))
        tp1_rr = abs(float(cand["tp1"]) - float(cand["entry"])) / risk_dist if risk_dist > 0 else 0.0

        skip_reason = None
        if max_slots <= 0 or len(active_orders) >= max_slots:
            skip_reason = "MAX_5_SLOTS_FULL"
        elif any(o["symbol"] == cand["symbol"] for o in active_orders):
            skip_reason = "SYMBOL_SLOT_BUSY"
        elif ltf_id in used_ltf_waves or wave_cnt >= 2:
            skip_reason = "WAVE_LIMIT_OCCUPIED"
        elif wave_cnt == 1 and tp1_rr < SECOND_WAVE_MIN_TP1_RR:
            skip_reason = "SECOND_WAVE_TP1_LT_3R"

        if skip_reason:
            missed_item = dict(cand)
            missed_item.update(sizing)
            missed_item["pnl_usd"] = sizing["net_pnl_usd"]
            missed_item["skip_reason"] = skip_reason
            missed_slot_trades.append(missed_item)
            continue

        cand.update(sizing)
        cand["pnl_usd"] = sizing["net_pnl_usd"]
        active_orders.append({"symbol": cand["symbol"], "exit_ts": exit_ts, "net_pnl_usd": sizing["net_pnl_usd"], "trade": cand})
        used_ltf_waves.add(ltf_id)
        htf_wave_counts[htf_id] = wave_cnt + 1

    active_orders.sort(key=lambda x: x["exit_ts"])
    for o in active_orders:
        if eq < 1.0:
            break
        eq = round(eq + o["net_pnl_usd"], 4)
        o["trade"]["balance_after_usd"] = eq
        executed.append(o["trade"])
        pk = max(pk, eq)
        max_dd_u = max(max_dd_u, pk - eq)
        max_dd_p = max(max_dd_p, ((pk - eq) / pk * 100.0) if pk > 0 else 0.0)

    executed.sort(key=lambda x: x["signal_time"])
    missed_slot_trades.sort(key=lambda x: x["signal_time"])
    return executed, eq, max_dd_u, max_dd_p, missed_slot_trades
def run_sniper_backtest(csv_pattern: str = "data_15m/*_15m.csv", initial_capital: float = 5.0, report_path: str = "sniper_report.json") -> Dict:
    t0 = time.time()
    all_trades: List[Dict] = []
    allowed_symbols = set(load_symbols_from_file("dscoin.txt"))
    for filepath in sorted(glob.glob(csv_pattern)):
        symbol = os.path.basename(filepath).replace("_15m.csv", "")
        if allowed_symbols and symbol not in allowed_symbols:
            continue
        df = pd.read_csv(filepath)
        df.columns = [c.strip().lower() for c in df.columns]
        t_col = "timestamp" if "timestamp" in df.columns else ("time" if "time" in df.columns else df.columns)
        df["time"] = pd.to_datetime(df[t_col], utc=True, errors="coerce")
        df = df.dropna(subset=["time", "open", "high", "low", "close"]).sort_values("time").reset_index(drop=True)

        h4 = df.set_index("time").resample("4h").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna().reset_index()
        h4["timestamp"] = h4["time"].astype(str)
        h4_idx_map = np.searchsorted(h4["time"].to_numpy(), df["time"].to_numpy(), side="right") - 1

        pip_size = infer_pip_size(float(df["close"].median()))
        engine = SniperEngine(SniperConfig(pip_size=pip_size))
        cached_h4, cached_res, i = -1, None, 800
        while i < len(df) - 32:
            closed_h4_idx = int(h4_idx_map[i]) - 1
            if closed_h4_idx < 40:
                i += 4
                continue
            if closed_h4_idx != cached_h4:
                cached_res = MarketStructureAnalyzer(h4.iloc[max(0, closed_h4_idx + 1 - 250) : closed_h4_idx + 1]).analyze()
                cached_h4 = closed_h4_idx

            if not cached_res:
                i += 4
                continue

            htf_rej = cached_res.get("HTF_FVG_REJECTION")
            has_v2_struct = cached_res.get("HAS_BOS") and cached_res.get("IDM_SWEPT") and cached_res.get("TREND") in ("BULLISH", "BEARISH")
            if not htf_rej and not has_v2_struct:
                i += 4
                continue

            setups_now = []
            if htf_rej:
                htf_rej_ctx = dict(cached_res)
                htf_rej_ctx["TREND"] = htf_rej["direction"]
                s_rej = engine.build_sniper_sweep_setup(htf_rej_ctx, df.iloc[max(0, i - 32) : i + 1], ltf_tf="15m", htf_fvg_rejection_mode=True)
                if s_rej:
                    setups_now.append(s_rej)

            if not setups_now and has_v2_struct:
                s15 = engine.build_sniper_sweep_setup(cached_res, df.iloc[max(0, i - 32) : i + 1], ltf_tf="15m")
                if s15:
                    setups_now.append(s15)

            if not setups_now:
                i += 4
                continue

            min_step = 4
            for setup in setups_now:
                res = engine.execute_and_manage(setup, df.iloc[i + 1 : min(len(df), i + 300)])
                if res and res.get("status") == "CLOSED":
                    sl_pips = abs(float(setup["entry"]) - float(setup["sl"])) / pip_size
                    pnl_pips = float(res.get("pnl_pips", 0.0))
                    bars_held = int(res.get("bars_held", 4))
                    fill_off = max(1, int(res.get("fill_offset", 1)))
                    all_trades.append({
                        "symbol": symbol, "setup_type": setup["setup_type"], "entry_mode": setup.get("entry_mode", "V2_OB_LIMIT"),
                        "ltf_tf": "15m", "setup_score": setup["setup_score"],
                        "ltf_swing_time": setup["ltf_swing_time"], "ob_time": setup["ob_time"], "pip_size": pip_size,
                        "signal_time": str(df.iloc[i]["time"]), "fill_time": str(df.iloc[min(len(df) - 1, i + fill_off)]["time"]),
                        "exit_time": str(df.iloc[min(len(df) - 1, i + max(1, bars_held))]["time"]), "direction": setup["direction"],
                        "entry": setup["entry"], "sl": setup["sl"], "tp1": setup["tp1"], "tp2": setup["tp2"],
                        "exit_price": res["exit_price"], "exit_reason": res["exit_reason"], "pnl_pips": round(pnl_pips, 2),
                        "rr": round((pnl_pips / sl_pips) if sl_pips > 0 else 0.0, 2), "pnl_usd": 0.0, "balance_after_usd": 0.0,
                    })
                    min_step = max(min_step, bars_held)
            i += min_step

    executed, eq, max_dd_u, max_dd_p, missed_slot_trades = simulate_portfolio_and_capital(all_trades, initial_capital=initial_capital)
    rr_list = [t["rr"] for t in executed]
    win_rr_list = [t["rr"] for t in executed if t["pnl_usd"] > 0]
    wins = len(win_rr_list)
    missed_wins = sum(1 for m in missed_slot_trades if m["pnl_usd"] > 0)
    summary = {
        "initial_capital_usd": round(initial_capital, 4), "final_capital_usd": round(eq, 4),
        "total_pnl_usd": round(eq - initial_capital, 4), "total_trades": len(executed),
        "wins": wins, "losses": len(executed) - wins,
        "winrate_pct": round(wins / len(executed) * 100.0, 2) if executed else 0.0,
        "avg_win_rr": round(float(np.mean(win_rr_list)), 2) if win_rr_list else 0.0,
        "expectancy_rr": round(float(np.mean(rr_list)), 2) if rr_list else 0.0,
        "total_rr": round(float(np.sum(rr_list)), 2) if rr_list else 0.0,
        "max_drawdown_usd": round(max_dd_u, 4), "max_drawdown_pct": round(max_dd_p, 2),
        "missed_slot_count": len(missed_slot_trades), "missed_slot_wins": missed_wins,
        "missed_slot_total_rr": round(float(np.sum([m["rr"] for m in missed_slot_trades])), 2) if missed_slot_trades else 0.0,
        "stopped_due_to_low_capital": eq < 1.0, "elapsed_seconds": round(time.time() - t0, 2),
    }
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "trades": executed, "missed_slot_trades": missed_slot_trades}, f, ensure_ascii=False, indent=2)
    print("\n=== TỔNG KẾT SNIPER ĐỘC LẬP (CHECKPOINT v8.0) ===")
    for k, v in summary.items():
        print(f"{k}: {v}")
    return {"summary": summary, "trades": executed, "missed_slot_trades": missed_slot_trades}


if __name__ == "__main__":
    run_sniper_backtest()
