"""
曹丹平课题组文献目录 · 一键新增录用论文脚本
用法示例：
  python add_paper.py --dir 1 --doi 10.1016/j.geoen.2025.214309 --key "扩散模型三维重构"
  python add_paper.py --dir 2 --doi 10.1109/TGRS.2026.3693083 --key "纵横波阻抗直接估计" --push
"""
import argparse, datetime, json, os, subprocess, requests

SITE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(SITE_DIR, "papers.json")


def fetch_crossref(doi: str):
    clean = doi.strip().replace("https://doi.org/", "").replace("http://dx.doi.org/", "")
    r = requests.get(f"https://api.crossref.org/works/{clean}", timeout=12)
    r.raise_for_status()
    m = r.json()["message"]
    title = (m.get("title") or [""])[0]
    authors = ", ".join(
        " ".join(filter(None, [a.get("given"), a.get("family")]))
        for a in m.get("author", [])
    )
    journal = (m.get("container-title") or [""])[0]
    dp = (m.get("published") or m.get("created") or {}).get("date-parts", [[""]])[0]
    year = dp[0] if dp else ""
    vol = f", {m['volume']}" if m.get("volume") else ""
    iss = f"({m['issue']})" if m.get("issue") else ""
    pg = f", {m['page']}" if m.get("page") else ""
    return {
        "doi": clean,
        "title": title,
        "authors": authors,
        "venue": f"{journal}, {year}{vol}{iss}{pg}",
        "url": f"https://doi.org/{clean}",
    }


def main():
    ap = argparse.ArgumentParser(description="根据方向与 DOI 自动抓取并同步至课题组文献网站")
    ap.add_argument("--dir", required=True, choices=["1", "2", "3", "4"], help="方向编号：1岩石物理 2储层预测 3DAS 4多场融合")
    ap.add_argument("--doi", required=True, help="论文 DOI")
    ap.add_argument("--key", default="最新录用", help="4-10字中文主题短语")
    ap.add_argument("--push", action="store_true", help="自动 git commit & push 同步线上网站")
    args = ap.parse_args()

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    meta = fetch_crossref(args.doi)
    max_n = max((p.get("n", 0) for p in db["papers"]), default=0)
    entry = {
        "n": max_n + 1,
        "category": args.dir,
        "key": args.key,
        "title": meta["title"],
        "en_title": "",
        "url": meta["url"],
        "authors": meta["authors"],
        "venue": meta["venue"],
        "doi": meta["doi"],
        "isNew": True,
    }
    db["papers"].insert(0, entry)
    db["updated"] = datetime.date.today().isoformat()

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    print(f"✅ 已写入 papers.json（编号 {entry['n']}）：{entry['title']}")

    if args.push:
        subprocess.run(["git", "-C", SITE_DIR, "add", "papers.json"], check=True)
        subprocess.run(["git", "-C", SITE_DIR, "commit", "-m", f"Add paper: {entry['doi']}"], check=True)
        subprocess.run(["git", "-C", SITE_DIR, "push"], check=True)
        print("🚀 已推送到远程仓库，线上网页约 30 秒刷新，展板二维码无需更改！")


if __name__ == "__main__":
    main()
