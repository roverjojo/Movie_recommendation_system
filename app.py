from flask import Flask, render_template, request, session, redirect, jsonify
from data_loader import load_movies
from recommender import recommend
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os, ast, random
import pandas as pd

app = Flask(__name__)
app.secret_key = os.urandom(24)

movies_df = pd.read_csv('tmdb_5000_movies.csv')
credits_df = pd.read_csv('tmdb_5000_credits.csv')

# Extract director from crew column
def get_director(crew_str):
    try:
        crew_list = ast.literal_eval(crew_str)
        for member in crew_list:
            if member.get('job') == 'Director':
                return member.get('name')
    except:
        return None

credits_df['director'] = credits_df['crew'].apply(get_director)

# Merge director & cast info into movies_df
movies_df = movies_df.merge(
    credits_df[['movie_id', 'director', 'cast']],
    left_on='id',
    right_on='movie_id',
    how='left'
)

# Extract year from release_date
movies_df['year'] = pd.to_datetime(movies_df['release_date'], errors='coerce').dt.year

# -------------------
# Database setup
# -------------------
def get_db():
    return sqlite3.connect("users.db")

# -------------------
# Auth routes
# -------------------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT password FROM users WHERE email=?", (email,))
        row = cur.fetchone()
        con.close()

        if row and check_password_hash(row[0], password):
            session["user"] = email
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "error": "Invalid email or password"}), 401

    return render_template("login.html")


@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        con = get_db()
        cur = con.cursor()
        cur.execute("INSERT INTO users (email,password) VALUES (?,?)", (email,password))
        con.commit()

        return redirect("/login")

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# -------------------
# Main pages
# -------------------
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return render_template("dashboard.html")

# -------------------
# Analytics endpoints
# -------------------
@app.route("/analytics/top_genres")
def top_genres():
    from collections import Counter
    # List of common genres
    valid_genres = ["Action","Drama","Comedy","Romance","Thriller","Horror","Adventure","Sci-Fi","Fantasy"]
    genres = []

    for g in movies_df['genres'].dropna():
        for vg in valid_genres:
            if vg.lower() in g.lower():
                genres.append(vg)
    top = Counter(genres).most_common(8)
    return jsonify(top)

@app.route("/analytics/top_directors")
def top_directors():
    from collections import Counter
    directors = movies_df['director'].dropna().tolist()
    top = Counter(directors).most_common(8)
    return jsonify(top)

# Search endpoint
@app.route('/analytics/search', methods=['POST'])
def search_analytics():
    data = request.json
    search_type = data.get('type')       # "movie", "director", "genre"
    search_term = data.get('query', '').strip().lower()

    if not search_term:
        return jsonify({"results": []})

    results = []

    # ---------- Movie search ----------
    if search_type == 'movie':
        df_filtered = movies_df[movies_df['title'].str.lower().str.contains(search_term)]
        for _, row in df_filtered.iterrows():
            results.append({
                "name": row['title'],
                "count": 1,
                "rating": row['vote_average'],
                "top_movies": [{
                    "title": row['title'],
                    "rating": row['vote_average'],
                    "poster_url": row.get('poster_path', '')
                }],
                "trend": {
                    "labels": [str(row['year'])] if not pd.isna(row['year']) else [],
                    "values": [1]
                }
            })

    # ---------- Director search ----------
    elif search_type == 'director':
        df_filtered = movies_df[movies_df['director'].dropna().str.lower().str.contains(search_term)]
        if not df_filtered.empty:
            top_movies = df_filtered.sort_values('vote_average', ascending=False).head(5)
            trend_series = df_filtered.groupby('year').size().sort_index()
            results.append({
                "name": search_term.title(),
                "count": len(df_filtered),
                "rating": round(df_filtered['vote_average'].mean(), 1),
                "top_movies": [
                    {
                        "title": m['title'],
                        "rating": m['vote_average'],
                        "poster_url": m.get('poster_path', '')
                    } for _, m in top_movies.iterrows()
                ],
                "trend": {
                    "labels": [str(y) for y in trend_series.index if not pd.isna(y)],
                    "values": [int(v) for v in trend_series.values]
                }
            })

    # ---------- Genre search ----------
    elif search_type == 'genre':
        df_filtered = movies_df[movies_df['genres'].dropna().str.lower().str.contains(search_term)]
        if not df_filtered.empty:
            top_movies = df_filtered.sort_values('vote_average', ascending=False).head(5)
            trend_series = df_filtered.groupby('year').size().sort_index()
            results.append({
                "name": search_term.title(),
                "count": len(df_filtered),
                "rating": round(df_filtered['vote_average'].mean(), 1),
                "top_movies": [
                    {
                        "title": m['title'],
                        "rating": m['vote_average'],
                        "poster_url": m.get('poster_path', '')
                    } for _, m in top_movies.iterrows()
                ],
                "trend": {
                    "labels": [str(y) for y in trend_series.index if not pd.isna(y)],
                    "values": [int(v) for v in trend_series.values]
                }
            })

    return jsonify({"results": results})


# Optional: genre stats for charts
@app.route("/analytics/genres")
def genre_stats():
    valid_genres = ["Action","Drama","Comedy","Romance","Thriller","Horror","Adventure","Sci-Fi","Fantasy"]
    genres = []

    for g in movies_df['genres'].dropna():
        for vg in valid_genres:
            if vg.lower() in g.lower():
                genres.append(vg)

    from collections import Counter
    top = Counter(genres).most_common(10)
    return jsonify(top)

@app.route("/analytics/trends", methods=["POST"])
def analytics_trends():
    data = request.json
    metric = data.get("metric", "genre")
    limit = int(data.get("limit", 8))

    labels = []
    values = []

    if metric == "genre":
        # Count number of movies per genre
        valid_genres = ["Action","Drama","Comedy","Romance","Thriller","Horror","Adventure","Sci-Fi","Fantasy"]
        genres_list = []
        for g in movies_df['genres'].dropna():
            for vg in valid_genres:
                if vg.lower() in g.lower():
                    genres_list.append(vg)
        from collections import Counter
        top = Counter(genres_list).most_common(limit)
        labels = [t[0] for t in top]
        values = [t[1] for t in top]

    elif metric == "director":
        directors = movies_df['director'].dropna().tolist()
        from collections import Counter
        top = Counter(directors).most_common(limit)
        labels = [t[0] for t in top]
        values = [t[1] for t in top]

    elif metric == "year":
        # Number of movies per year
        year_counts = movies_df['year'].dropna().astype(int).value_counts().sort_index()
        labels = [str(y) for y in year_counts.index]
        values = [int(v) for v in year_counts.values]

    elif metric == "rating":
        # Average rating per genre (top N genres)
        valid_genres = ["Action","Drama","Comedy","Romance","Thriller","Horror","Adventure","Sci-Fi","Fantasy"]
        genre_avg = {}
        for vg in valid_genres:
            df_g = movies_df[movies_df['genres'].str.lower().str.contains(vg.lower(), na=False)]
            if not df_g.empty:
                genre_avg[vg] = round(df_g['vote_average'].mean(), 2)
        top = dict(sorted(genre_avg.items(), key=lambda x: x[1], reverse=True)[:limit])
        labels = list(top.keys())
        values = list(top.values())

    return jsonify({
        "labels": labels,
        "values": values
    })

@app.route("/movies.json")
def movies_json():
    titles = list(movies_df["title"].values)
    random.shuffle(titles)

    return jsonify([
        {"title": t, "poster": "https://via.placeholder.com/300x450?text=Movie"}
        for t in titles[:50]
    ])

@app.route("/api/recommend", methods=["POST"])
def api_recommend():
    if "user" not in session:
        return jsonify({"error": "unauthorized"}), 401

    data = request.get_json(force=True)
    movie_name = data.get("movie", "").strip().lower()

    if not movie_name:
        return jsonify([])

    # Lowercase matching
    movies_df['title_lower'] = movies_df['title'].str.lower()

    if movie_name not in movies_df['title_lower'].values:
        return jsonify([])

    # Call your existing recommend function
    recs = recommend(movie_name)

    # Ensure it returns a list of dicts with title and poster
    return jsonify(recs)


if __name__ == "__main__":
    app.run(debug=True)