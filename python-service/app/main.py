import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)


@app.route("/greet")
def greet():
    name = request.args.get("name", "world")
    return render_template_string("<h1>Hello {{ name }}</h1>", name=name)


@app.route("/fetch")
def fetch():
    url = request.args.get("url", "https://example.com")
    resp = requests.get(url, timeout=5)
    return jsonify(status=resp.status_code, length=len(resp.content))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
