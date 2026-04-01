from flask import Flask, render_template, jsonify
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

app = Flask(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

TEAM_ABBREV = {
    "巨": "巨人", "De": "DeNA", "Ｄ": "DeNA", "中": "中日",
    "神": "阪神", "広": "広島", "ヤ": "ヤクルト",
    "西": "西武", "ソ": "ソフトバンク", "日": "日本ハム",
    "楽": "楽天", "ロ": "ロッテ", "オ": "オリックス",
}


def fetch_results():
    """NPB公式サイトからヤクルトスワローズの試合結果を取得する"""
    year = datetime.now().year
    month_now = datetime.now().month

    all_rows = []
    # シーズンは3月開幕
    for month in range(3, month_now + 1):
        url = f"https://npb.jp/games/{year}/schedule_{month:02d}_detail.html"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            resp.encoding = "utf-8"
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            all_rows.extend(_parse_table(soup))
        except requests.RequestException:
            pass

    if not all_rows:
        return None, "試合結果が見つかりませんでした"

    # 日付で降順ソート（最新が先頭）
    def sort_key(r):
        try:
            return datetime.strptime(f"{year}/{r['date']}", "%Y/%m/%d")
        except ValueError:
            return datetime.min

    all_rows.sort(key=sort_key, reverse=True)
    return all_rows[:20], None


def _parse_table(soup):
    """BeautifulSoupオブジェクトからヤクルト試合結果を抽出する"""
    results = []
    table = soup.find("table")
    if not table:
        return results

    for row in table.find_all("tr"):
        row_id = row.get("id", "")
        date_match = re.match(r"date(\d{2})(\d{2})", row_id)
        if not date_match:
            continue

        month = int(date_match.group(1))
        day = int(date_match.group(2))
        date_str = f"{month}/{day}"

        cells = row.find_all("td")
        if not cells:
            continue

        match_cell = cells[0]
        team1_div = match_cell.find("div", class_="team1")
        team2_div = match_cell.find("div", class_="team2")
        score1_div = match_cell.find("div", class_="score1")
        score2_div = match_cell.find("div", class_="score2")
        state_div = match_cell.find("div", class_="state")

        if not team1_div or not team2_div:
            continue

        team1 = team1_div.get_text(strip=True)
        team2 = team2_div.get_text(strip=True)

        if "ヤクルト" not in (team1, team2):
            continue

        # スコアがない（未試合）はスキップ
        if not score1_div or not score2_div:
            continue
        score1 = score1_div.get_text(strip=True)
        score2 = score2_div.get_text(strip=True)
        state = state_div.get_text(strip=True) if state_div else ""
        if state != "-" or not score1.isdigit() or not score2.isdigit():
            continue

        s1, s2 = int(score1), int(score2)

        if team2 == "ヤクルト":
            opponent = team1
            yakult_score, opp_score = s2, s1
            score_str = f"{s2}-{s1}"
        else:
            opponent = team2
            yakult_score, opp_score = s1, s2
            score_str = f"{s1}-{s2}"

        if yakult_score > opp_score:
            result = "win"
        elif yakult_score < opp_score:
            result = "loss"
        else:
            result = "draw"

        # 球場
        stadium = ""
        if len(cells) > 1:
            place_div = cells[1].find("div", class_="place")
            if place_div:
                stadium = place_div.get_text(strip=True)

        # 責任投手
        pitcher = ""
        if len(cells) > 3:
            pit_divs = cells[3].find_all("div", class_="pit")
            prefix = "勝：" if result == "win" else "敗：" if result == "loss" else ""
            for d in pit_divs:
                text = d.get_text(strip=True)
                if prefix and text.startswith(prefix):
                    pitcher = text[len(prefix):]
                    break

        results.append({
            "date": date_str,
            "opponent": opponent,
            "game_num": "",
            "stadium": stadium,
            "attendance": "",
            "duration": "",
            "score": score_str,
            "result": result,
            "starter": "",
            "pitcher": pitcher,
            "rank": "",
            "gb": "",
        })

    return results



@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/results")
def api_results():
    results, error = fetch_results()
    if error:
        return jsonify({"error": error}), 500
    return jsonify({"results": results, "count": len(results) if results else 0})


if __name__ == "__main__":
    app.run(debug=True, port=8080)
