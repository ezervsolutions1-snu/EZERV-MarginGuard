import uuid
from pathlib import Path
import pandas as pd
from flask import Flask, Response, jsonify, request
from services.preprocessing import DataError, read_csv, prepare
from services.analysis import analyze
from flask_cors import CORS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024
UPLOADS = Path(__file__).parent / "uploads"
UPLOADS.mkdir(exist_ok=True)
DATASETS, RESULTS = {}, {}  # in memory: restarting the server clears them
CORS(app, origins=["http://localhost:5173"])


@app.errorhandler(DataError)
def bad_data(e):
    return jsonify(error=str(e)), 422


@app.errorhandler(Exception)
def failure(e):
    code = getattr(e, "code", 500)
    if code == 500:
        app.logger.exception(e)
    return jsonify(error=getattr(e, "description", "Processing failed. See the server log.")), code


@app.post("/api/upload")
def upload():
    f = request.files.get("file")
    if not f or not f.filename.lower().endswith(".csv"):
        return jsonify(error="Please upload a .csv file."), 400
    uid = uuid.uuid4().hex
    path = UPLOADS / f"{uid}.csv"
    f.save(path)
    df = read_csv(path)
    DATASETS[uid] = path
    return jsonify(id=uid, rows=len(df), columns=list(df.columns),
                   preview=df.head(8).fillna("").to_dict("records"))


@app.post("/api/analyze")
def run():
    body = request.get_json(silent=True) or {}
    if body.get("id") not in DATASETS:
        return jsonify(error="Upload the file again."), 404
    try:
        s = float(body.get("support", 0.005))
        c = float(body.get("confidence", 0.3))
        l = float(body.get("lift", 1.0))
        assert 0 < s <= 1 and 0 <= c <= 1 and 0 <= l <= 1000
    except (ValueError, TypeError, AssertionError):
        return jsonify(error="Support must be in (0, 1], confidence in [0, 1], lift 0 or more."), 400
    baskets, summary = prepare(read_csv(DATASETS[body["id"]]))
    RESULTS[body["id"]] = {"summary": summary, **analyze(baskets, s, c, l)}
    response = jsonify(RESULTS[body["id"]])
    RESULTS[body["id"]]["baskets"] = [{"basket_id": n, "product": p}
                                      for n, basket in enumerate(baskets, 1) for p in basket]
    return response


@app.get("/api/results")
def results():
    r = RESULTS.get(request.args.get("id"))
    r = r and {k: v for k, v in r.items() if k != "baskets"}
    return jsonify(r) if r else (jsonify(error="No results yet."), 404)


@app.get("/api/export/<kind>")
def export(kind):
    r = RESULTS.get(request.args.get("id"), {})
    if kind not in r or kind in ("summary", "warning"):
        return jsonify(error="Nothing to export."), 404
    # stop spreadsheet apps treating product names as formulas
    rows = [{k: "'" + v if isinstance(v, str) and v[:1] in "=+-@" else v for k, v in x.items()} for x in r[kind]]
    return Response(pd.DataFrame(rows).to_csv(index=False), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={kind}.csv"})


if __name__ == "__main__":
    app.run(port=5001)