🎬 Movie Recommendation System

An AI-powered movie recommendation system that suggests movies based on user preferences using Machine Learning (TF-IDF + Cosine Similarity).

🚀 Features

🔍 Recommend movies based on:
Movie title
Genre
Actor
Director
Keywords

🎯 Content-based filtering using NLP
🖼️ Fetch movie posters dynamically using TMDB API
⚡ Fast recommendations with caching
🌐 Interactive dashboard UI
🧠 Tech Stack
Backend: Python, Flask
Machine Learning: Scikit-learn
NLP: TF-IDF Vectorization
Frontend: HTML, CSS, JavaScript
API: TMDB (for posters)

📂 Dataset Used
tmdb_5000_movies.csv
tmdb_5000_credits.csv

Key Columns:
Title
Genres
Keywords
Cast
Crew
Overview

⚙️ How It Works
Data Preprocessing
Combine genres, cast, keywords, director into a single feature
Clean and normalize text
Vectorization
Convert text → numerical vectors using TF-IDF
Similarity Calculation
Use Cosine Similarity to find similar movies
Recommendation
Return top similar movies + posters

🛠️ Installation & Setup
1. Clone Repository
git clone https://github.com/your-username/Movie_recommendation_system.git
cd Movie_recommendation_system

2. Create Virtual Environment
python -m venv env
env\Scripts\activate   # Windows

3. Install Dependencies
pip install -r requirements.txt

4. Add TMDB API Key
Create a .env file:
TMDB_KEY=your_api_key_here

⚠️ Do NOT upload this file to GitHub

5. Run the App
python app.py

Open:

http://127.0.0.1:5000

📌 API Endpoints
Get All Movies
GET /movies
Get Recommendations
POST /api/recommend

Body:
{
  "movie": "Inception"
}

⚡ Improvements Implemented
Poster caching (reduces API calls)
Flexible search (title + keyword + actor)
Error handling for API failures
Clean UI dashboard

🚧 Future Improvements
🔹 Add collaborative filtering
🔹 Use deep learning embeddings
🔹 Integrate vector database (FAISS)
🔹 Add user login & personalization

❓ Challenges Faced
Data cleaning (JSON parsing, missing values)
Handling API failures
Matching user queries correctly
Performance optimization
📈 Scaling Strategy
Use caching (Redis)
Batch processing for large datasets
Async API calls
Vector databases for fast similarity search

🤝 Contributing
Feel free to fork and improve the project!

📄 License
This project is open-source and available under the MIT License.