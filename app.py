from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file

from scraper import create_word_report, fetch_twitter_posts, parse_date

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
EXPORT_DIR = BASE_DIR / "generated"
EXPORT_DIR.mkdir(exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/api/generate")
def generate():
    payload = request.get_json(force=True)
    username = payload.get("username", "").strip()
    start_date_text = payload.get("start_date", "").strip()
    end_date_text = payload.get("end_date", "").strip()
    limit = int(payload.get("limit", 100))

    if not username:
        return jsonify({"error": "账号不能为空"}), 400

    try:
        start_date = parse_date(start_date_text)
        end_date = parse_date(end_date_text)
    except ValueError:
        return jsonify({"error": "日期格式错误，请使用 YYYY-MM-DD"}), 400

    if start_date > end_date:
        return jsonify({"error": "开始日期不能晚于结束日期"}), 400

    if limit <= 0 or limit > 1000:
        return jsonify({"error": "最大抓取条数需在 1-1000 之间"}), 400

    try:
        posts = fetch_twitter_posts(username, start_date, end_date, limit)
    except Exception as exc:
        return jsonify({"error": f"抓取失败：{exc}"}), 500

    report_path = create_word_report(username, posts, EXPORT_DIR)
    return jsonify(
        {
            "message": f"文档生成成功，共 {len(posts)} 条内容",
            "download_url": f"/download/{report_path.name}",
            "count": len(posts),
        }
    )


@app.get("/download/<path:filename>")
def download(filename: str):
    target = EXPORT_DIR / filename
    if not target.exists():
        return jsonify({"error": "文件不存在"}), 404

    return send_file(target, as_attachment=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
