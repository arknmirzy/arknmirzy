"""Buat grafik kontribusi 31 hari terakhir sebagai SVG."""
import json, os, urllib.request

def fetch():
    q = '{user(login:"arknmirzy"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    cal = json.load(urllib.request.urlopen(req, timeout=60))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]][-31:]

def render(days):
    top = max(4, max(c for _, c in days))
    top += -top % 4
    x = lambda i: 60 + i * 910 / max(1, len(days) - 1)
    y = lambda c: 300 - c * 220 / top
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 350" font-family="Segoe UI,Arial,sans-serif" font-size="12" fill="#c9d1d9">',
         '<rect width="1000" height="350" rx="8" fill="#0d1117"/>',
         '<text x="500" y="38" text-anchor="middle" font-size="20" fill="#fff">Mirza\'s Contribution Graph</text>']
    for k in range(5):
        v = top * k // 4
        o.append(f'<path d="M60 {y(v):.1f}H970" stroke="#30363d"/><text x="48" y="{y(v)+4:.1f}" text-anchor="end">{v}</text>')
    pts = " ".join(f"{x(i):.1f},{y(c):.1f}" for i, (_, c) in enumerate(days))
    o.append(f'<polygon points="60,300 {pts} {x(len(days)-1):.1f},300" fill="#fff" opacity=".15"/>')
    o.append(f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="2.5"/>')
    for i, (d, c) in enumerate(days):
        o.append(f'<circle cx="{x(i):.1f}" cy="{y(c):.1f}" r="3.5" fill="#fff"/><text x="{x(i):.1f}" y="320" text-anchor="middle">{int(d[8:])}</text>')
    o.append(f'<text x="500" y="342" text-anchor="middle">{days[0][0]} - {days[-1][0]}</text></svg>')
    return "".join(o)

if __name__ == "__main__":
    os.makedirs("dist", exist_ok=True)
    days = fetch()
    if any(c for _, c in days):
        svg = render(days)
    else:
        # data kosong: pertahankan grafik terakhir yang berisi
        url = "https://raw.githubusercontent.com/arknmirzy/arknmirzy/output/activity.svg"
        try:
            svg = urllib.request.urlopen(url, timeout=60).read().decode()
        except OSError:
            svg = ""
        if not any(f'text-anchor="end">{v}<' in svg for v in range(5, 1000)):
            svg = open("assets/activity-cadangan.svg").read()
        print("::warning::Data kontribusi kosong, memakai grafik terakhir")
    open("dist/activity.svg", "w").write(svg)
