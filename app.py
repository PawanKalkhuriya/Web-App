from flask import Flask, render_template, request
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

def get_station_distance(origin: str, destination: str, gauge: str = "S") -> str:
    url = "https://rbs.indianrail.gov.in/ShortPath/ShortPathServlet"

    payload = {
        "srcCode": origin.strip().upper(),
        "destCode": destination.strip().upper(),
        "gaugeType": gauge,
        "distance": "goods",
        "PageName": "ShortPath",
    }

    resp = requests.post(url, data=payload, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    total_distance = None
    for row in soup.find_all("tr"):
        cols = row.find_all("td")
        if len(cols) >= 4:
            try:
                dist = float(cols[3].get_text(strip=True))
                total_distance = dist
            except ValueError:
                continue

    if total_distance:
        return f"{total_distance} KM"
    else:
        return "⚠️ Distance not found"

@app.route("/", methods=["GET", "POST"])
def index():
    distance = None
    if request.method == "POST":
        origin = request.form.get("origin")
        destination = request.form.get("destination")
        if origin and destination:
            distance = get_station_distance(origin, destination)
    return render_template("index.html", distance=distance)

if __name__ == "__main__":
    app.run(debug=True)