"""Step 1-2: load the dataset, clean it, and turn each record into a searchable chunk."""
from pathlib import Path
import pandas as pd


def load_dataset(path) -> pd.DataFrame:
    """Read a CSV or JSON file and clean missing / duplicate records."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        df = pd.read_json(path)
    else:
        df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in ("question", "answer") if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required column(s): {', '.join(missing)}.")
    df = df.dropna(how="all")
    text_cols = [c for c in df.columns if df[c].dtype == object or str(df[c].dtype).startswith("str")]
    for c in text_cols:
        df[c] = df[c].astype("string").str.strip()
    # records without a question or an answer are not useful for retrieval
    required = ["question", "answer"]
    df = df.dropna(subset=required)
    df = df[(df[required] != "").all(axis=1)]
    df = df.drop_duplicates(subset=required).reset_index(drop=True)
    if df.empty:
        raise ValueError("Dataset has no rows with a non-empty question and answer.")
    return df


def build_documents(df: pd.DataFrame) -> list[dict]:
    """Convert each row into one text chunk plus metadata for source display."""
    docs = []
    for i, row in df.iterrows():
        category = row.get("category", "General")
        text = f"Category: {category}\nQuestion: {row['question']}\nAnswer: {row['answer']}"
        docs.append({"doc_id": int(row["id"]) if "id" in df.columns else i + 1,
                     "category": str(category), "question": str(row["question"]),
                     "answer": str(row["answer"]), "text": text})
    return docs
