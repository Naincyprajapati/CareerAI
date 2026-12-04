import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score

# Load dataset
data = pd.read_csv("resume_dataset.csv")

X = data["skills"]
y = data["job_role"]

# Create ML model
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", LogisticRegression(max_iter=1000))
])

# Train model
model.fit(X, y)

# Check training accuracy
predictions = model.predict(X)
accuracy = accuracy_score(y, predictions)

print("Model Training Successful!")
print("Training Accuracy:", accuracy * 100, "%")

# Save trained model
with open("career_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("ML Model Saved Successfully!")