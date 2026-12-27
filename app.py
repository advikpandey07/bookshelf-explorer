"""Search books by subject or genre and compare the most popular ones.

Data comes from Open Library (free, no API key).

Run:  python app.py     (the app opens in your web browser)
"""
import json
import webbrowser
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from threading import Timer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

import pandas as pd

FOLDER = Path(__file__).parent

# Open Library asks apps to identify themselves. Add your email inside the brackets.
USER_AGENT = "BestsellerLibrary/1.0 ()"

STORES = {"in": "amazon.in", "com": "amazon.com"}

SORTS = {
    "popular": "Most popular",
    "rating": "Highest rated",
    "reviews": "Most ratings",
    "newest": "Newest",
}

cache = {}  # remembers searches, so the same one is not fetched twice


# ---------- 1. Fetch from Open Library ----------
def fetch_books(subject):
    words = subject.replace('"', " ").strip()
    if words.lower() in cache:
        return cache[words.lower()]

    params = {
        "q": f'subject:"{words}"',
        "sort": "readinglog",  # most added to readers' shelves first
        "limit": 24,
        "fields": "key,title,author_name,cover_i,first_publish_year,"
                  "ratings_average,ratings_count,readinglog_count",
    }
    request = Request(
        "https://openlibrary.org/search.json?" + urlencode(params),
        headers={"User-Agent": USER_AGENT},
    )
    with urlopen(request, timeout=30) as reply:
        results = json.load(reply).get("docs", [])

    cache[words.lower()] = results
    return results


# ---------- 2. Clean and compare with pandas ----------
def make_table(results):
    columns = ["key", "title", "author_name", "cover_i", "first_publish_year",
               "ratings_average", "ratings_count", "readinglog_count"]
    df = pd.DataFrame(results).reindex(columns=columns)
    df = df.dropna(subset=["title"]).drop_duplicates(subset=["key"])

    for column in ["cover_i", "first_publish_year", "ratings_average",
                   "ratings_count", "readinglog_count"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["author"] = df["author_name"].map(lambda names: names[0] if isinstance(names, list) and names else "Unknown author")
    df["rank"] = range(1, len(df) + 1)  # popularity order
    return df


def sort_books(df, order):
    if order == "rating":
        return df.sort_values(["ratings_average", "ratings_count"], ascending=False)
    if order == "reviews":
        return df.sort_values("ratings_count", ascending=False)
    if order == "newest":
        return df.sort_values("first_publish_year", ascending=False)
    return df.sort_values("rank")


def winners(df):
    """Pick the books that stand out."""
    picks = [("Most popular", df.iloc[0], "green")]

    rated = df.dropna(subset=["ratings_average", "ratings_count"])
    if len(rated):
        # A fair score: 5 stars from 2 people should not beat 4.5 from 500
        typical = rated["ratings_count"].median()
        average = rated["ratings_average"].mean()
        score = (rated["ratings_average"] * rated["ratings_count"] + average * typical) / (
            rated["ratings_count"] + typical
        ).replace(0, 1)
        picks.append(("Best rated", rated.loc[score.idxmax()], "burgundy"))
        picks.append(("Most ratings", rated.loc[rated["ratings_count"].idxmax()], "navy"))

    dated = df.dropna(subset=["first_publish_year"])
    if len(dated):
        picks.append(("Newest", dated.loc[dated["first_publish_year"].idxmax()], "gold"))
    return picks


# ---------- 3. Turn the results into HTML ----------
def text(value):
    return escape(str(value))


def rating_text(book):
    if pd.isna(book["ratings_average"]):
        return "No rating yet"
    count = "" if pd.isna(book["ratings_count"]) else f" ({int(book['ratings_count']):,})"
    return f'<span class="stars">&#9733;</span> {book["ratings_average"]:.1f}{count}'


def year_text(book):
    year = book["first_publish_year"]
    return "Year unknown" if pd.isna(year) else str(int(year))


def cover_html(book):
    if pd.isna(book["cover_i"]):
        return '<div class="no-cover">No cover</div>'
    url = f"https://covers.openlibrary.org/b/id/{int(book['cover_i'])}-M.jpg"
    return f'<img src="{url}" alt="Cover of {text(book["title"])}">'


def amazon_link(book, store):
    words = book["title"]
    if book["author"] != "Unknown author":
        words += " " + book["author"]
    return escape(f"https://www.{STORES[store]}/s?" + urlencode({"k": words, "i": "stripbooks"}))


def results_html(df, order, store):
    boxes = "".join(
        f'<div class="pick {colour}"><span>{label}</span><strong>{text(book["title"])}</strong>'
        f'<span>{text(book["author"])} &middot; {rating_text(book)}</span></div>'
        for label, book, colour in winners(df)
    )
    cards = "".join(
        f'<article class="book">'
        f'<span class="rank">No. {book["rank"]}</span>'
        f'{cover_html(book)}'
        f'<h3>{text(book["title"])}</h3>'
        f'<p class="author">{text(book["author"])} &middot; {year_text(book)}</p>'
        f'<p>{rating_text(book)}</p>'
        f'<a href="{amazon_link(book, store)}" target="_blank" rel="noopener">Check price on Amazon</a>'
        f'</article>'
        for _, book in sort_books(df, order).iterrows()
    )
    return f'<div class="picks">{boxes}</div><div class="books">{cards}</div>'

def options(choices, selected):
    return "".join(
        f'<option value="{value}"{" selected" if value == selected else ""}>{label}</option>'
        for value, label in choices.items()
    )


def build_page(subject, store, order):
    chips = "".join(
        f'<a href="/?{urlencode({"subject": name, "store": store})}">{name}</a>'
        for name in ["Fiction", "Fantasy", "Romance", "History", "Science", "Python"]
    )
    content = f'<p class="message">Pick a topic or search for your own.</p><nav class="chips">{chips}</nav>'
    if subject:
        try:
            df = make_table(fetch_books(subject))
            content = results_html(df, order, store) if len(df) else '<p class="message">No books found.</p>'
        except HTTPError as error:
            content = f'<p class="message">The search failed (error {error.code}). Open Library may be busy, so try again in a minute.</p>'
        except (URLError, TimeoutError):
            content = '<p class="message">Could not connect. Check your internet and try again.</p>'
        except ValueError:
            content = '<p class="message">Open Library sent an unreadable reply. Try again.</p>'

    template = Template((FOLDER / "template.html").read_text(encoding="utf-8"))
    return template.substitute(
        subject=escape(subject),
        stores=options({"in": "Amazon India", "com": "Amazon US"}, store),
        sorts=options(SORTS, order),
        content=content,
    )


# ---------- 4. A small web server ----------
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/style.css":
            self.send((FOLDER / "style.css").read_bytes(), "text/css")
        elif url.path == "/":
            query = parse_qs(url.query)
            subject = query.get("subject", [""])[0].strip()[:100]
            store = query.get("store", ["in"])[0]
            order = query.get("sort", ["popular"])[0]
            page = build_page(subject, store if store in STORES else "in", order)
            self.send(page.encode("utf-8"), "text/html; charset=utf-8")
        else:
            self.send_error(404)

    def send(self, body, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    address = "http://localhost:8000"
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print(f"Running at {address}  (press Ctrl+C to stop)")
    Timer(1, webbrowser.open, [address]).start()  # open the default browser
    server.serve_forever()
