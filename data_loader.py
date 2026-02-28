import pandas as pd
import ast

def load_movies():
    movies = pd.read_csv("tmdb_5000_movies.csv")
    credits = pd.read_csv("tmdb_5000_credits.csv")

    df = movies.merge(credits, on="title")

    df = df[['title','genres','keywords','cast','crew','overview']].dropna()

    for col in ['genres','keywords','cast','crew']:
        df[col] = df[col].apply(ast.literal_eval)

    df['genres'] = df['genres'].apply(lambda x: " ".join([i['name'] for i in x]))
    df['keywords'] = df['keywords'].apply(lambda x: " ".join([i['name'] for i in x]))

    df['cast'] = df['cast'].apply(lambda x: " ".join([i['name'] for i in x[:3]]))

    df['director'] = df['crew'].apply(
        lambda x: next((i['name'] for i in x if i['job']=='Director'), "")
    )

    df['features'] = df['genres'] + " " + df['keywords'] + " " + df['cast'] + " " + df['director'] + " " + df['overview']

    return df[['title','features']]
