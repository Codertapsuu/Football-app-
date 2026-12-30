"""TV1: đọc, làm sạch và ghép dữ liệu."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "players_clean.csv"

SEASON_START, SEASON_END = "2025-07-01", "2026-06-30"
MIN_MINUTES = 450
POSITION_GROUPS = {"Goalkeeper": "GK", "Defender": "DF",
                   "Midfield": "MF", "Attack": "FW"}


def read_csv(name, cols):
    """Đọc một file trong data/raw, chỉ lấy các cột cần dùng."""
    path = RAW / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Thiếu file {path}")
    return pd.read_csv(path, usecols=cols, low_memory=False)


def build_players():
    """Ghép dữ liệu thô thành bảng sạch và lưu ra players_clean.csv."""
    apps = read_csv("appearances", ["game_id", "player_id", "date", "yellow_cards",
                                    "red_cards", "goals", "assists", "minutes_played"])
    apps["date"] = pd.to_datetime(apps["date"])
    apps = apps[apps["date"].between(SEASON_START, SEASON_END)]

    stats = apps.groupby("player_id", as_index=False).agg(
        matches=("game_id", "nunique"),
        minutes=("minutes_played", "sum"),
        goals=("goals", "sum"),
        assists=("assists", "sum"),
        yellow=("yellow_cards", "sum"),
        red=("red_cards", "sum"),
    )

    # Các vị trí đã thực sự ra sân trong mùa
    lineups = read_csv("game_lineups", ["game_id", "player_id", "position"])
    played = lineups.merge(apps[["game_id", "player_id"]], on=["game_id", "player_id"])
    positions = (
        played.dropna(subset=["position"])
        .groupby(["player_id", "position"]).size()
        .reset_index(name="times")
        .sort_values(["player_id", "times"], ascending=[True, False])
        .groupby("player_id")["position"].agg(", ".join)
        .rename("positions_played").reset_index()
    )

    players = read_csv("players", ["player_id", "name", "date_of_birth",
                                   "country_of_citizenship", "position", "sub_position",
                                   "height_in_cm", "current_club_name",
                                   "market_value_in_eur"])
    players = players.drop_duplicates("player_id").rename(columns={
        "current_club_name": "club",
        "country_of_citizenship": "nationality",
        "market_value_in_eur": "value_eur",
        "height_in_cm": "height",
    })

    df = players.merge(stats, on="player_id").merge(positions, on="player_id", how="left")

    born = pd.to_datetime(df["date_of_birth"], errors="coerce")
    df["age"] = ((pd.Timestamp(SEASON_END) - born).dt.days // 365.25).astype("Int64")
    df["position_group"] = df["position"].map(POSITION_GROUPS)
    df[["club", "nationality"]] = df[["club", "nationality"]].fillna("Không rõ")
    df["positions_played"] = df["positions_played"].fillna(df["sub_position"])

    # Chỉ tính chỉ số trên 90 phút khi đá đủ nhiều
    enough = df["minutes"].where(df["minutes"] >= MIN_MINUTES)
    df["goals_p90"] = (df["goals"] * 90 / enough).round(2)
    df["assists_p90"] = (df["assists"] * 90 / enough).round(2)
    df["cards_p90"] = ((df["yellow"] + df["red"]) * 90 / enough).round(2)

    df = df.drop(columns=["date_of_birth", "position"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    return df


def load_players():
    """Hàm dùng chung cho cả nhóm."""
    if OUT.exists():
        return pd.read_csv(OUT)
    return build_players()


if __name__ == "__main__":
    table = build_players()
    print("Số cầu thủ:", len(table))
    print(table.sort_values("goals", ascending=False)
          [["name", "club", "age", "goals", "minutes"]].head(10).to_string(index=False))