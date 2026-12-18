"""Etap EDA 3: statystyki, zależności i wykresy z tabel zagregowanych (bez czytania surowych plików).

Wejście: reports/eda/audit_*.csv (scripts/audit_data.py), data/processed/targets_*.csv i sets.csv
(scripts/prepare_data.py), opcjonalnie reports/eda/card_*_stats.csv (scripts/fetch_cards.py).

Wyjście: reports/eda/eda_*.csv, reports/eda/summary.md (najważniejsze liczby) i wykresy
w reports/figures/eda/.

Użycie:
    python scripts/eda.py --config config/base.yaml
"""
from __future__ import annotations

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from src.config import load_config  # noqa: E402
from src.data.eda_stats import (counts_summary, dist_stats, variance_decomposition,  # noqa: E402
                                vif, weighted_slope, within_group)
from src.data.sets import load_sets, normalize_colors  # noqa: E402
from src.paths import resolve  # noqa: E402

BLUE, ORANGE, AQUA, GREY, INK, INK2 = "#257de0", "#f47230", "#00b894", "#b5b5b5", "#191919", "#666666"
CARD_FEATURES = ["creature_share", "cheap_creature_share", "mean_cmc", "mean_power", "mean_toughness",
                 "flying_share", "removal_share"]
PLAY_BOOSTER_FROM = "MKM"


def _style() -> None:
    plt.rcParams.update({
        "figure.dpi": 150, "savefig.dpi": 200, "font.size": 9, "axes.edgecolor": GREY,
        "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
        "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.spines.top": False,
        "axes.spines.right": False, "lines.linewidth": 2, "legend.frameon": False,
    })


class Report:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def h(self, title: str) -> None:
        self.lines += ["", f"## {title}", ""]

    def kv(self, key: str, val) -> None:
        if isinstance(val, float):
            val = f"{val:.4g}"
        self.lines.append(f"- {key}: {val}")

    def table(self, df: pd.DataFrame, digits: int = 3) -> None:
        df = df.round(digits).astype(object).where(df.notna(), "")
        head = "| " + " | ".join(map(str, df.columns)) + " |"
        sep = "| " + " | ".join("---" for _ in df.columns) + " |"
        body = ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)]
        self.lines += ["", head, sep, *body, ""]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    args = ap.parse_args()
    cfg = load_config(args.config)
    _style()
    tdir, fdir, pdir = (resolve(cfg["eda"]["tables"]), resolve(cfg["eda"]["figures"]),
                        resolve(cfg["paths"]["processed"]))
    fdir.mkdir(parents=True, exist_ok=True)
    order = [s.code for s in load_sets(cfg)]
    flags = {s.code: s.flags for s in load_sets(cfg)}
    rep = Report()
    rep.lines.append("# EDA: najważniejsze liczby (generowane przez scripts/eda.py)")

    structure = pd.read_csv(tdir / "audit_structure.csv")
    checks = pd.read_csv(tdir / "audit_checks.csv")
    missing = pd.read_csv(tdir / "audit_missing.csv")
    counts = pd.read_csv(tdir / "audit_counts.csv", dtype={"value": "string"})
    pairs = pd.read_csv(pdir / "targets_pairs.csv")
    sets_t = pd.read_csv(pdir / "targets_sets.csv")
    meta = pd.read_csv(pdir / "sets.csv") if (pdir / "sets.csv").exists() else pd.DataFrame({"set": order})
    present = [c for c in order if c in set(sets_t["set"])]

    # --- A. Struktura i integralność -------------------------------------------------------
    rep.h("A. Struktura i integralność")
    rep.kv("dodatki z danymi", f"{len(present)} z {len(order)}")
    rep.kv("gry (wiersze) łącznie", int(checks["rows_total"].sum()))
    rep.kv("gry po filtrze typu wydarzenia", int(checks["rows_event"].sum()))
    rep.table(structure[["set", "tar_gz", "has_main_colors", "n_columns", "n_game_columns", "n_deck_columns", "n_drawn_columns",
                         "draft_time_min", "draft_time_max", "event_types", "missing_game_columns"]])
    rep.table(checks)
    miss = missing.groupby("column").agg(max_share=("share_missing", "max"),
                                         sets_with_missing=("n_missing", lambda x: int((x > 0).sum())))
    rep.lines.append("Braki: największy udział w dodatku i liczba dodatków z jakimkolwiek brakiem")
    rep.table(miss.reset_index())

    # Kolory: jaka część gier ma dokładnie dwa kolory główne (tylko one wchodzą do Y).
    mc = counts[counts["dim"] == "main_colors"].copy()
    mc["value"] = mc["value"].fillna("<NA>")
    mc["n_colors"] = mc["value"].map(lambda v: 0 if v in ("<NA>", "") else len(v))
    ncol = mc.groupby(["set", "n_colors"])["n"].sum().unstack(fill_value=0)
    ncol_share = ncol.div(ncol.sum(axis=1), axis=0)
    ncol_share.to_csv(tdir / "eda_main_colors_count_share.csv")
    rep.lines.append("Udział gier według liczby kolorów głównych (średnio po dodatkach)")
    rep.table(ncol_share.mean().rename("share").reset_index())

    # --- num_turns na poziomie gier -------------------------------------------------------
    rep.h("B. Rozkład num_turns (gry)")
    # Wszystkie gry: przekrój on_play jest w każdym formacie pliku (main_colors nie zawsze).
    games = counts[counts["dim"] == "on_play"].groupby(["set", "num_turns"])["n"].sum().reset_index()
    g_stats = counts_summary(games, ["set"])
    short = games[games["num_turns"] <= 3].groupby("set")["n"].sum() / games.groupby("set")["n"].sum()
    long_ = games[games["num_turns"] >= 20].groupby("set")["n"].sum() / games.groupby("set")["n"].sum()
    g_stats["share_le3"] = g_stats["set"].map(short).fillna(0)
    g_stats["share_ge20"] = g_stats["set"].map(long_).fillna(0)
    g_stats.to_csv(tdir / "eda_num_turns_by_set.csv", index=False)
    pooled = games.groupby("num_turns")["n"].sum()
    for k, v in dist_stats(pooled.index.to_numpy(), pooled.to_numpy()).items():
        rep.kv(f"wszystkie gry: {k}", v)
    rep.table(g_stats[["set", "n", "mean", "median", "sd", "skew", "excess_kurtosis", "p01", "p99",
                       "share_le3", "share_ge20"]])

    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    for s in present:
        h = games[games["set"] == s].set_index("num_turns")["n"]
        ax.plot(h.index, h / h.sum(), color=GREY, lw=0.8, alpha=0.7)
    ax.plot(pooled.index, pooled / pooled.sum(), color=BLUE, lw=2, label="wszystkie dodatki")
    ax.set_xlabel("num_turns"); ax.set_ylabel("udział gier"); ax.set_xlim(0, 25)
    ax.legend(); fig.tight_layout(); fig.savefig(fdir / "num_turns_rozklad.png"); plt.close(fig)

    # Przekroje: on_play, won, rank, mulligany, splash, poziom gracza.
    rep.lines.append("Średnia num_turns w przekrojach (wszystkie dodatki razem)")
    cuts = []
    for dim in ["on_play", "won", "rank", "num_mulligans", "has_splash", "user_game_win_rate_bucket",
                "game_number"]:
        d = counts[counts["dim"] == dim]
        if d.empty:
            continue
        s_ = counts_summary(d.groupby(["value", "num_turns"])["n"].sum().reset_index(), ["value"])
        s_.insert(0, "dim", dim)
        cuts.append(s_[["dim", "value", "n", "mean", "median", "sd"]])
    if cuts:
        cuts = pd.concat(cuts)
        cuts.to_csv(tdir / "eda_num_turns_by_covariate.csv", index=False)
        rep.table(cuts)

    # --- Y(s,p) i Y(s) ----------------------------------------------------------------------
    rep.h("B. Zmienna celu Y(s,p) i Y(s)")
    inc = pairs[pairs["included"]].copy()
    rep.kv("obserwacje (s,p) w P(s)", len(pairs))
    rep.kv("obserwacje powyżej progu gier", len(inc))
    rep.lines.append("Pary poniżej progu:")
    rep.table(pairs[~pairs["included"]][["set", "pair", "n_games"]])
    for name, col in [("Y(s,p)", inc["y_pair"]), ("Y(s)", sets_t["y_set"]), ("Y_all(s)", sets_t["y_all"])]:
        d = dist_stats(col.to_numpy(), np.ones(len(col)))
        rep.kv(name, f"min {d['min']:.3f}, max {d['max']:.3f}, rozstęp {d['max'] - d['min']:.3f}, "
                     f"średnia {d['mean']:.3f}, mediana {d['median']:.3f}, sd {d['sd']:.3f}, "
                     f"skośność {d['skew']:.2f}, kurtoza {d['excess_kurtosis']:.2f}")
    sw = stats.shapiro(sets_t["y_set"]) if len(sets_t) >= 3 else None
    if sw:
        rep.kv("Shapiro-Wilk Y(s): p", float(sw.pvalue))
    vd = variance_decomposition(inc)
    for k, v in vd.items():
        rep.kv(f"wariancja Y(s,p): {k}", v)
    # Szum pomiaru: błąd standardowy Y(s,p) i Y(s) względem rozrzutu.
    se_set = inc.groupby("set")["se_pair"].apply(lambda x: np.sqrt((x ** 2).sum()) / len(x))
    rep.kv("SE Y(s,p): mediana", float(inc["se_pair"].median()))
    rep.kv("SE Y(s,p): max", float(inc["se_pair"].max()))
    rep.kv("SE Y(s): mediana", float(se_set.median()))
    rep.kv("rzetelność Y(s,p) w obrębie dodatku: 1 - śr. SE² / wariancja w dodatku",
           1 - float((inc["se_pair"] ** 2).mean()) / vd["var_within_set"])
    rep.kv("rzetelność Y(s): 1 - śr. SE(s)² / wariancja Y(s)",
           1 - float((se_set ** 2).mean()) / float(sets_t["y_set"].var()))
    games_share = inc.groupby("set")["n_games"].agg(lambda x: x.max() / x.min())
    rep.kv("popularność par: max/min liczby gier w dodatku, mediana", float(games_share.median()))
    rep.kv("popularność par: max/min liczby gier w dodatku, max", float(games_share.max()))
    # Mediana zamiast średniej: czy wnioski zależą od ogona rozkładu num_turns?
    med = (counts[counts["dim"] == "main_colors"].assign(pair=lambda d: d["value"].fillna("").map(
        lambda v: normalize_colors(v) if v and all(c in "WUBRG" for c in v) else v)))
    med = med.merge(inc[["set", "pair"]], on=["set", "pair"])
    pair_med = counts_summary(med.groupby(["set", "pair", "num_turns"])["n"].sum().reset_index(),
                              ["set", "pair"])
    trimmed = inc.merge(pair_med[["set", "pair", "median"]], on=["set", "pair"])
    rep.kv("Spearman Y(s,p) średnia vs mediana num_turns",
           float(stats.spearmanr(trimmed["y_pair"], trimmed["median"]).statistic))
    yd = sets_t.assign(diff=sets_t["y_all"] - sets_t["y_set"])
    rep.kv("Y_all(s) - Y(s): średnia", float(yd["diff"].mean()))
    rep.kv("Y_all(s) - Y(s): min / max", f"{yd['diff'].min():.3f} / {yd['diff'].max():.3f}")
    rep.kv("Spearman Y(s) vs Y_all(s)", float(stats.spearmanr(yd["y_set"], yd["y_all"]).statistic))
    sets_t.merge(se_set.rename("se_set"), on="set").to_csv(tdir / "eda_targets_sets.csv", index=False)

    # Wykres: Y(s,p) w dodatkach, w kolejności premier.
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    xs = {s: i for i, s in enumerate(present)}
    ax.scatter(inc["set"].map(xs), inc["y_pair"], s=10, color=GREY, label="Y(s,p)", zorder=2)
    st = sets_t.set_index("set").loc[present]
    ax.scatter(range(len(present)), st["y_set"], s=28, color=BLUE, label="Y(s)", zorder=3,
               edgecolors="white", linewidths=1)
    ax.scatter(range(len(present)), st["y_all"], s=22, color=ORANGE, marker="D", label="Y_all(s)",
               zorder=3, edgecolors="white", linewidths=1)
    if PLAY_BOOSTER_FROM in xs:
        ax.axvline(xs[PLAY_BOOSTER_FROM] - 0.5, color=INK2, lw=1, ls="--")
        ax.text(xs[PLAY_BOOSTER_FROM] - 0.4, ax.get_ylim()[1], "Play Boostery", va="top", fontsize=7,
                color=INK2)
    ax.set_xticks(range(len(present)), present, rotation=90, fontsize=7)
    ax.set_ylabel("średnia liczba tur"); ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=7)
    fig.tight_layout(); fig.savefig(fdir / "y_pary_i_dodatki.png"); plt.close(fig)

    # --- Czas: między dodatkami i w czasie życia formatu --------------------------------------
    rep.h("B/E. Czas")
    if "release_date" in meta and meta["release_date"].notna().any():
        tm = sets_t.merge(meta[["set", "release_date"]], on="set")
        tm["release_date"] = pd.to_datetime(tm["release_date"])
        tm = tm.dropna(subset=["release_date"]).sort_values("release_date")
        rho = stats.spearmanr(tm["release_date"].map(pd.Timestamp.toordinal), tm["y_set"])
        rep.kv("Spearman Y(s) vs data premiery", f"{rho.statistic:.3f} (p = {rho.pvalue:.3f})")
        if PLAY_BOOSTER_FROM in set(tm["set"]):
            cut = tm.loc[tm["set"] == PLAY_BOOSTER_FROM, "release_date"].iloc[0]
            pre, post = tm[tm["release_date"] < cut]["y_set"], tm[tm["release_date"] >= cut]["y_set"]
            mw = stats.mannwhitneyu(pre, post)
            rep.kv("Y(s) przed / od MKM (średnia)", f"{pre.mean():.3f} (n={len(pre)}) / {post.mean():.3f} "
                   f"(n={len(post)}), Mann-Whitney p = {mw.pvalue:.3f}")
    dd = counts[counts["dim"] == "draft_date"].copy()
    if not dd.empty:
        dd["date"] = pd.to_datetime(dd["value"], errors="coerce")
        dd = dd.dropna(subset=["date"])
        dd["week"] = ((dd["date"] - dd.groupby("set")["date"].transform("min")).dt.days // 7).astype(int)
        wk = dd.groupby(["set", "week"]).apply(
            lambda g: pd.Series({"n": g["n"].sum(), "mean": np.average(g["num_turns"], weights=g["n"])}),
            include_groups=False).reset_index()
        wk["dev"] = wk["mean"] - wk["set"].map(sets_t.set_index("set")["y_all"])
        wk.to_csv(tdir / "eda_turns_by_week.csv", index=False)
        ew = cfg["eda"]["early_weeks"]
        early = wk.assign(early=wk["week"] < ew).groupby(["set", "early"]).apply(
            lambda g: np.average(g["mean"], weights=g["n"]), include_groups=False).unstack()
        if {True, False} <= set(early.columns):
            diff = (early[True] - early[False]).dropna()
            rep.kv(f"tempo w pierwszych {ew} tygodniach minus później: średnia po dodatkach", float(diff.mean()))
            rep.kv("  min / max", f"{diff.min():.3f} / {diff.max():.3f}")
            rep.kv("  dodatki z szybszym początkiem", f"{int((diff < 0).sum())} z {len(diff)}")
            share_early = wk[wk["week"] < ew].groupby("set")["n"].sum() / wk.groupby("set")["n"].sum()
            rep.kv(f"udział gier z pierwszych {ew} tygodni, mediana", float(share_early.median()))
        fig, ax = plt.subplots(figsize=(6.4, 3.2))
        big = wk[wk["n"] >= 2000]
        for s in big["set"].unique():
            g = big[big["set"] == s]
            ax.plot(g["week"], g["dev"], color=GREY, lw=0.8, alpha=0.7)
        avg = big.groupby("week").apply(lambda g: np.average(g["dev"], weights=g["n"]), include_groups=False)
        ax.plot(avg.index, avg.to_numpy(), color=BLUE, lw=2, label="średnia ważona liczbą gier")
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_xlabel("tydzień od pierwszego draftu w danych"); ax.set_ylabel("tury względem Y_all(s)")
        ax.legend(); fig.tight_layout(); fig.savefig(fdir / "tempo_w_czasie_formatu.png"); plt.close(fig)

    # Skład populacji graczy między dodatkami (obciążenie Y przez mieszankę rang).
    rk = counts[counts["dim"] == "rank"].groupby(["set", "value"])["n"].sum().unstack(fill_value=0)
    if not rk.empty:
        rk_share = rk.div(rk.sum(axis=1), axis=0)
        rk_share.to_csv(tdir / "eda_rank_share_by_set.csv")
        top = [c for c in ["mythic", "diamond"] if c in rk_share.columns]
        if top:
            hi = rk_share[top].sum(axis=1).rename("share_diamond_mythic")
            m = sets_t.set_index("set").join(hi).dropna()
            rep.kv("udział gier diamond+mythic: min / max",
                   f"{m['share_diamond_mythic'].min():.3f} / {m['share_diamond_mythic'].max():.3f}")
            rep.kv("Spearman udział diamond+mythic vs Y_all(s)",
                   float(stats.spearmanr(m["share_diamond_mythic"], m["y_all"]).statistic))

    # --- C. Cechy kart ----------------------------------------------------------------------
    cps = tdir / "card_pair_stats.csv"
    if cps.exists():
        rep.h("C. Wstępne cechy kart a Y")
        cp = pd.read_csv(cps).merge(inc[["set", "pair", "y_pair"]], on=["set", "pair"])
        feats = [f for f in CARD_FEATURES if f in cp and cp[f].notna().any()]
        desc = cp[feats].describe().T
        desc["skew"] = cp[feats].skew()
        rep.table(desc.reset_index())
        corr = cp[feats].corr(method="spearman")
        corr.to_csv(tdir / "eda_feature_corr.csv")
        rep.lines.append("Korelacje Spearmana między cechami")
        rep.table(corr.reset_index())
        rep.lines.append("VIF (cechy standaryzowane)")
        rep.table(vif(cp[feats]).reset_index())
        wg = within_group(cp, feats + ["y_pair"])
        rows = []
        for f in feats:
            ok = cp[[f, "y_pair"]].notna().all(axis=1)
            pooled_r = stats.spearmanr(cp.loc[ok, f], cp.loc[ok, "y_pair"])
            within_r = stats.spearmanr(wg.loc[ok, f], wg.loc[ok, "y_pair"])
            sm = cp.groupby("set")[[f, "y_pair"]].mean()
            between_r = stats.spearmanr(sm[f], sm["y_pair"])
            rows.append({"feature": f, "rho_pooled": pooled_r.statistic, "p_pooled": pooled_r.pvalue,
                         "rho_within_set": within_r.statistic, "p_within": within_r.pvalue,
                         "rho_between_sets": between_r.statistic, "p_between": between_r.pvalue})
        ft = pd.DataFrame(rows)
        ft.to_csv(tdir / "eda_feature_target.csv", index=False)
        rep.lines.append("Cecha a Y(s,p): razem, w obrębie dodatku (po odjęciu średnich), między dodatkami")
        rep.table(ft)

        fig, ax = plt.subplots(figsize=(5.6, 4.4))
        im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set_xticks(range(len(feats)), feats, rotation=60, ha="right", fontsize=7)
        ax.set_yticks(range(len(feats)), feats, fontsize=7)
        ax.grid(False)
        for i in range(len(feats)):
            for j in range(len(feats)):
                ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=6,
                        color="white" if abs(corr.iloc[i, j]) > 0.6 else INK)
        fig.colorbar(im, ax=ax, shrink=0.8, label="rho Spearmana")
        fig.tight_layout(); fig.savefig(fdir / "korelacje_cech.png"); plt.close(fig)

    css = tdir / "card_set_stats.csv"
    if css.exists():
        cs = pd.read_csv(css).merge(sets_t, on="set")
        if cs["b1_cheap_common_creatures"].notna().sum() >= 3:
            r = stats.spearmanr(cs["b1_cheap_common_creatures"], cs["y_set"], nan_policy="omit")
            pr = stats.pearsonr(*cs[["b1_cheap_common_creatures", "y_set"]].dropna().to_numpy().T)
            rep.kv("cecha B1 vs Y(s): Spearman", f"{r.statistic:.3f} (p = {r.pvalue:.3f})")
            rep.kv("cecha B1 vs Y(s): Pearson", f"{pr.statistic:.3f} (p = {pr.pvalue:.3f})")
            fig, ax = plt.subplots(figsize=(4.6, 3.4))
            ax.scatter(cs["b1_cheap_common_creatures"], cs["y_set"], color=BLUE, s=24,
                       edgecolors="white", linewidths=1)
            for _, row in cs.iterrows():
                ax.annotate(row["set"], (row["b1_cheap_common_creatures"], row["y_set"]), fontsize=6,
                            color=INK2, xytext=(3, 2), textcoords="offset points")
            ax.set_xlabel("udział commonowych stworzeń o koszcie 1–2"); ax.set_ylabel("Y(s)")
            fig.tight_layout(); fig.savefig(fdir / "b1_cecha_vs_y.png"); plt.close(fig)

    # --- D. Obserwacje odstające ------------------------------------------------------------
    rep.h("D. Obserwacje odstające")
    y = sets_t.set_index("set")["y_set"]
    mad = stats.median_abs_deviation(y, scale="normal")
    rz = ((y - y.median()) / mad).rename("robust_z")
    out_sets = rz[rz.abs() > 2.5]
    rep.kv("dodatki z |robust z| > 2,5", ", ".join(f"{k} ({v:.2f})" for k, v in out_sets.items()) or "brak")
    rep.kv("robust z dodatków nietypowych",
           ", ".join(f"{k} ({rz[k]:.2f})" for k in rz.index if "atypical" in flags.get(k, set())))
    inc["dev"] = inc["y_pair"] - inc.groupby("set")["y_pair"].transform("mean")
    pz = (inc["dev"] / inc["dev"].std()).abs()
    rep.lines.append("Pary najdalej od średniej swojego dodatku (|z| > 2,5)")
    rep.table(inc.assign(z=inc["dev"] / inc["dev"].std())[pz > 2.5][["set", "pair", "n_games", "y_pair", "z"]])

    # --- Definicja num_turns -----------------------------------------------------------------
    tvd_path = tdir / "audit_turns_vs_draws.csv"
    if tvd_path.exists() and tvd_path.stat().st_size > 5:
        rep.h("Definicja num_turns (próbka, kolumny drawn_*)")
        tvd = pd.read_csv(tvd_path, dtype={"on_play": "string"})
        tvd = tvd[(tvd["num_turns"] >= 4) & (tvd["num_turns"] <= 16)]
        for op, g in tvd.groupby("on_play"):
            slope = weighted_slope(g["num_turns"], g["drawn_mean"], g["n"])
            cov = np.average(g["opening_hand_mean"] / (7 - g["mulligans_mean"]), weights=g["n"])
            rep.kv(f"on_play={op}: przyrost dobranych kart na 1 turę", slope)
            rep.kv(f"on_play={op}: pokrycie ręki startowej przez kolumny kart", float(cov))
            rep.kv(f"on_play={op}: przyrost po korekcie pokrycia", slope / cov if cov else np.nan)
        fig, ax = plt.subplots(figsize=(4.6, 3.4))
        for (op, g), col in zip(tvd.groupby("on_play"), [BLUE, ORANGE]):
            agg = g.groupby("num_turns").apply(lambda d: np.average(d["drawn_mean"], weights=d["n"]),
                                               include_groups=False)
            ax.plot(agg.index, agg.to_numpy(), color=col, marker="o", ms=4,
                    label="na zagraniu" if op == "True" else "na dobraniu")
        ax.set_xlabel("num_turns"); ax.set_ylabel("dobrane karty (śr.)"); ax.legend()
        fig.tight_layout(); fig.savefig(fdir / "num_turns_vs_dobrane.png"); plt.close(fig)

    (tdir / "summary.md").write_text("\n".join(rep.lines) + "\n", encoding="utf-8")
    print(f"Zapisano {tdir / 'summary.md'} i wykresy w {fdir}")


if __name__ == "__main__":
    main()
