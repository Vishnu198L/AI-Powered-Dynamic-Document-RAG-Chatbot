import csv
import sys
import time
import re

from pathlib import Path


# Project directory

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR))


# Import existing RAG chatbot

from rag import get_answer


# File paths

TEST_PATH = BASE_DIR / "evaluation" / "test_questions.csv"

REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

REPORT_PATH = REPORT_DIR / "evaluation_results.csv"


# Normalize text

def normalize_text(text):

    text = text.lower()

    text = text.replace(",", "")

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# Load test questions

with open(TEST_PATH, "r", encoding="utf-8") as file:

    questions = list(csv.DictReader(file))


print("\n================================")
print("        RAG EVALUATION")
print("================================")

print("Total test questions:", len(questions))


# Store evaluation results

results = []


# Evaluate each question

for i, item in enumerate(questions, start=1):

    question = item["question"]

    expected_keywords = item["expected_keywords"].split("|")

    expected_source = item["expected_source"]

    print(f"\nQuestion {i}: {question}")


    # Start response timer

    start_time = time.perf_counter()


    try:

        # Generate answer using fresh conversation history

        result = get_answer(question, [])

        answer = result["answer"]

        sources = result["sources"]


        # Calculate response time

        response_time = round(
            time.perf_counter() - start_time, 2
        )


        # Normalize answer

        normalized_answer = normalize_text(answer)


        # Check expected keywords

        matched_keywords = []

        for keyword in expected_keywords:

            if normalize_text(keyword) in normalized_answer:

                matched_keywords.append(keyword)


        # Calculate keyword coverage

        keyword_score = round(
            len(matched_keywords)
            / len(expected_keywords) * 100,
            2
        )


        # Check answer correctness proxy

        if keyword_score == 100:

            answer_status = "PASS"

        else:

            answer_status = "FAIL"


        # Check expected source retrieval

        if expected_source == "NONE":

            source_status = "N/A"

        elif any(
            expected_source.lower() in source.lower()
            for source in sources
        ):

            source_status = "PASS"

        else:

            source_status = "FAIL"


        # Store results

        results.append({

            "question": question,

            "expected_keywords": item["expected_keywords"],

            "generated_answer": answer,

            "expected_source": expected_source,

            "retrieved_sources": " | ".join(sources),

            "keyword_score": keyword_score,

            "answer_status": answer_status,

            "source_status": source_status,

            "response_time_seconds": response_time
        })


        # Display results

        print("Answer:", answer)

        print("Keyword Score:", keyword_score, "%")

        print("Answer Status:", answer_status)

        print("Source Status:", source_status)

        print("Response Time:", response_time, "seconds")


    except Exception as error:

        print("Error:", error)

        results.append({

            "question": question,

            "expected_keywords": item["expected_keywords"],

            "generated_answer": str(error),

            "expected_source": expected_source,

            "retrieved_sources": "",

            "keyword_score": 0,

            "answer_status": "ERROR",

            "source_status": "ERROR",

            "response_time_seconds": round(
                time.perf_counter() - start_time, 2
            )
        })


# Save evaluation report

fieldnames = [
    "question",
    "expected_keywords",
    "generated_answer",
    "expected_source",
    "retrieved_sources",
    "keyword_score",
    "answer_status",
    "source_status",
    "response_time_seconds"
]


with open(
    REPORT_PATH,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()

    writer.writerows(results)


# Evaluation summary

total_questions = len(results)

passed = sum(
    result["answer_status"] == "PASS"
    for result in results
)

failed = sum(
    result["answer_status"] == "FAIL"
    for result in results
)

errors = sum(
    result["answer_status"] == "ERROR"
    for result in results
)

successful_results = [
    result for result in results
    if result["answer_status"] != "ERROR"
]

pass_rate = (
    passed / len(successful_results) * 100
    if successful_results else 0
)

average_response_time = (
    sum(
        result["response_time_seconds"]
        for result in successful_results
    ) / len(successful_results)
    if successful_results else 0
)


# Display final summary

print("\n================================")
print("       EVALUATION SUMMARY")
print("================================")

print("Total Questions:", total_questions)

print("Passed:", passed)

print("Failed:", failed)

print("Errors:", errors)

print("Keyword Pass Rate:", round(pass_rate, 2), "%")

print(
    "Average Response Time:",
    round(average_response_time, 2),
    "seconds"
)

print("\nEvaluation report saved successfully!")

print("Report location:", REPORT_PATH)