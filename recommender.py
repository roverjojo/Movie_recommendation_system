from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from data_loader import load_movies
import requests, os
from dotenv import load_dotenv

load_dotenv()
TMDB_KEY = os.getenv("TMDB_KEY")

movies = load_movies()

# Compute TF-IDF and similarity
tfidf = TfidfVectorizer(stop_words="english")
tfidf_matrix = tfidf.fit_transform(movies['features'])
similarity = cosine_similarity(tfidf_matrix)

# Poster caching to speed up API calls
poster_cache = {}

def get_poster(movie_title):
    # safety conversion
    if movie_title is None:
        return "https://via.placeholder.com/300x450?text=No+Poster"

    movie_title = str(movie_title)

    if movie_title in poster_cache:
        return poster_cache[movie_title]

    try:
        url = "https://api.themoviedb.org/3/search/movie"
        params = {
            "api_key": TMDB_KEY,
            "query": movie_title
        }

        r = requests.get(url, params=params, timeout=3)
        data = r.json()

        if data.get("results"):
            path = data["results"][0].get("poster_path")
            if path:
                full_url = "https://image.tmdb.org/t/p/w500" + path
                poster_cache[movie_title] = full_url
                return full_url

    except Exception as e:
        print("TMDB FAIL:", e)

    poster_cache[movie_title] = "https://via.placeholder.com/300x450?text=No+Poster"
    return poster_cache[movie_title]


def recommend(query, n=10):
    query = str(query).lower().strip()

    # lowercase helpers
    titles_lower = movies['title'].str.lower()
    features_lower = movies['features'].str.lower()

    results = []

    # --------------------------------------------------
    # CASE 1 → MOVIE TITLE → use similarity engine
    # --------------------------------------------------
    if query in titles_lower.values:
        idx = titles_lower[titles_lower == query].index[0]

        scores = list(enumerate(similarity[idx]))
        scores = sorted(scores, key=lambda x: x[1], reverse=True)[1:n+1]

        for i in scores:
            name = movies.iloc[i[0]].title
            results.append({
                "title": name,
                "poster": get_poster(str(name))
            })

        return results

    # --------------------------------------------------
    # CASE 2 → DIRECTOR / GENRE / ACTOR / KEYWORD
    # --------------------------------------------------
    matches = movies[features_lower.str.contains(query, na=False)]

    if matches.empty:
        return []

    for _, row in matches.head(n).iterrows():
        results.append({
            "title": row['title'],
            "poster": get_poster(str(row['title']))
        })

    return results
