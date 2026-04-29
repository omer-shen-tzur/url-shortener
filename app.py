from flask import Flask, request, redirect, render_template, jsonify
import random
import string
import json
import os
from datetime import datetime
from urllib.parse import urlparse

app = Flask(__name__)

DATA_FILE = "data.json"


def load_urls():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    return {}


def save_urls():
    with open(DATA_FILE, "w") as file:
        json.dump(url_map, file, indent=4)


url_map = load_urls()


def generate_short_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def is_valid_url(url):
    parsed = urlparse(url)
    return parsed.scheme in ["http", "https"] and parsed.netloc != ""


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/shorten", methods=["POST"])
def shorten():
    data = request.json
    original_url = data.get("url", "").strip()

    if not original_url:
        return {"error": "No URL provided"}, 400

    if not original_url.startswith("http"):
        original_url = "https://" + original_url

    if not is_valid_url(original_url):
        return {"error": "Invalid URL"}, 400

    short_code = generate_short_code()

    while short_code in url_map:
        short_code = generate_short_code()

    url_map[short_code] = {
        "url": original_url,
        "clicks": 0,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    save_urls()

    return {
        "short_url": f"http://127.0.0.1:5000/{short_code}"
    }


@app.route("/links")
def get_links():
    return jsonify(url_map)


@app.route("/delete/<short_code>", methods=["DELETE"])
def delete_link(short_code):
    if short_code in url_map:
        del url_map[short_code]
        save_urls()
        return {"message": "Link deleted successfully"}

    return {"error": "Link not found"}, 404


@app.route("/<short_code>")
def redirect_to_url(short_code):
    if short_code in url_map:
        url_map[short_code]["clicks"] += 1
        save_urls()
        return redirect(url_map[short_code]["url"])

    return "URL not found", 404


if __name__ == "__main__":
    app.run(debug=True)