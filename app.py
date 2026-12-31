"""Flask web app (used for Vercel deployment). Run with: python app.py"""
from flask import Flask, Response, render_template_string, request

from telemetry import DIST, compare, generate_telemetry, sectors

app = Flask(__name__)
DRIVERS = generate_telemetry()

PAGE = """<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>F1 Telemetry Tracker</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
 body{font-family:system-ui,sans-serif;max-width:960px;margin:auto;padding:16px;background:#15151e;color:#eee}
 h1{color:#e10600} table{width:100%;border-collapse:collapse} td,th{padding:6px;border-bottom:1px solid #444}
 select,input,button,a{margin:4px;padding:6px} a{color:#6cf}
</style>
<h1>F1 Telemetry Comparison &amp; Speed Tracker</h1>
<p>Simulated sample data, not official race telemetry.</p>
<form>
 Driver A <select name="a">{% for d in names %}<option {{'selected' if d==a}}>{{d}}</option>{% endfor %}</select>
 Driver B <select name="b">{% for d in names %}<option {{'selected' if d==b}}>{{d}}</option>{% endfor %}</select>
 From <input type="number" name="start" min="0" max="5000" step="100" value="{{start}}">
 To <input type="number" name="end" min="0" max="5000" step="100" value="{{end}}">
 <button>Compare</button>
</form>
<h3>{{a}}: {{'%.1f'|format(avg_a)}} km/h | {{b}}: {{'%.1f'|format(avg_b)}} km/h | Difference: {{'%+.1f'|format(avg_a-avg_b)}}</h3>
<h3>Faster: {{winner}}</h3>
<canvas id="speed"></canvas>
<canvas id="diff"></canvas>
<h2>Sector Performance</h2>
<table><tr><th>Sector</th><th>{{a}}</th><th>{{b}}</th><th>Difference</th></tr>
{% for r in rows %}<tr><td>{{r.Sector}}</td><td>{{'%.2f'|format(r.A)}}</td><td>{{'%.2f'|format(r.B)}}</td><td>{{'%+.2f'|format(r.Diff)}}</td></tr>{% endfor %}
</table>
<p><a href="/download?{{query}}">Download comparison CSV</a></p>
<script>
const x = {{dist|tojson}};
function draw(id, sets){
  new Chart(document.getElementById(id), {type:"line",
    data:{labels:x, datasets:sets.map(s=>({label:s[0], data:s[1], borderColor:s[2], pointRadius:0, borderWidth:2}))}});
}
draw("speed", [[{{a|tojson}}+" (A)", {{sa|tojson}}, "#e10600"], [{{b|tojson}}+" (B)", {{sb|tojson}}, "#00d2be"]]);
draw("diff", [["Speed difference A - B (km/h)", {{diff|tojson}}, "#b388ff"]]);
</script>
"""


def read_selection():
    names = list(DRIVERS)
    a = request.args.get("a", names[0])
    b = request.args.get("b", names[1])
    a = a if a in DRIVERS else names[0]
    b = b if b in DRIVERS else names[1]
    start = request.args.get("start", 0, type=int)
    end = request.args.get("end", 5000, type=int)
    start, end = max(0, min(start, 5000)), max(0, min(end, 5000))
    if start >= end:
        start, end = 0, 5000
    return a, b, start, end


@app.route("/")
def home():
    a, b, start, end = read_selection()
    df = compare(DRIVERS, a, b, start, end)
    avg_a, avg_b = df["A Speed"].mean(), df["B Speed"].mean()
    winner = a if avg_a > avg_b else b if avg_b > avg_a else "Tie"
    return render_template_string(
        PAGE, names=list(DRIVERS), a=a, b=b, start=start, end=end,
        avg_a=avg_a, avg_b=avg_b, winner=winner, rows=sectors(DRIVERS, a, b),
        query=request.query_string.decode(), dist=df[DIST].astype(int).tolist(),
        sa=df["A Speed"].round(1).tolist(), sb=df["B Speed"].round(1).tolist(),
        diff=df["Difference (km/h)"].round(1).tolist(),
    )


@app.route("/download")
def download():
    csv = compare(DRIVERS, *read_selection()).to_csv(index=False)
    return Response(csv, mimetype="text/csv", headers={
        "Content-Disposition": "attachment; filename=f1_telemetry_comparison.csv"})


if __name__ == "__main__":
    app.run(debug=True)
