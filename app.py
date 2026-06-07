from flask import Flask, render_template, request
import fitz
import os
import re
from collections import Counter

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def extract_text(pdf_path):

    doc = fitz.open(pdf_path)

    text = ""

    for page in doc:
        text += page.get_text()

    return text


def extract_keywords(text):

    important_words = [
        "VSEPR",
        "Feringa",
        "ATP",
        "DNA",
        "나노로봇",
        "입체장애",
        "분자모터",
        "분자기계",
        "MolView",
        "에테인",
        "에텐",
        "이중결합",
        "회전"
    ]

    found = []

    for word in important_words:
        if word in text:
            found.append(word)

    return found
    words = re.findall(r"[가-힣A-Za-z]{2,}", text)

    stopwords = {
        "그리고","하지만","또한","대한","통해",
        "이러한","탐구","결과","분자","구조",
        "있다","한다","하였다","위해"
    }

    words = [
        w for w in words
        if w not in stopwords
    ]

    counter = Counter(words)

    return [w for w, _ in counter.most_common(10)]


def generate_questions(text, keywords):

    questions = []

    if "Feringa" in keywords:
        questions.append(
            "Feringa 분자모터가 일방향 회전하는 원리는 무엇인가?"
        )

    if "ATP" in keywords:
        questions.append(
            "ATP 합성효소와 Feringa 모터의 공통점은 무엇인가?"
        )

    if "DNA" in keywords:
        questions.append(
            "DNA 오리가미 구조체는 어떤 원리로 제작되는가?"
        )

    if "입체장애" in keywords:
        questions.append(
            "입체장애가 분자의 회전에 어떤 영향을 주는가?"
        )

    if "에텐" in keywords:
        questions.append(
            "에테인과 에텐의 회전 가능성이 다른 이유는?"
        )

    questions.append(
        "이 탐구의 가장 큰 한계는 무엇인가?"
    )

    questions.append(
        "후속 연구로 무엇을 진행할 수 있는가?"
    )

    return questions
    questions = []

    for k in keywords[:5]:

        questions.append(
            f"{k}의 역할은 무엇인가?"
        )

        questions.append(
            f"왜 {k}가 중요한가?"
        )

    return questions


@app.route("/", methods=["GET", "POST"])
def index():

    keywords = []
    questions = []

    if request.method == "POST":

        file = request.files["pdf"]

        path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            file.filename
        )

        file.save(path)

        text = extract_text(path)

        keywords = extract_keywords(text)

        questions = generate_questions(
            text,
            keywords
        )

    return render_template(
        "index.html",
        keywords=keywords,
        questions=questions
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)