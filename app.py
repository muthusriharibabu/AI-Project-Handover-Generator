
from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


def clean_tasks(text):
    tasks = []
    seen = set()

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        # Remove bullets and numbering
        line = re.sub(r"^\s*(?:[-*•]+|\d+[.)]\s*)", "", line)
        line = line.strip()

        if not line:
            continue

        # Avoid duplicate tasks
        key = line.casefold()

        if key not in seen:
            tasks.append(line)
            seen.add(key)

    return tasks


@app.route("/generate", methods=["POST"])
def generate_report():

    data = request.get_json(silent=True) or {}

    project_name = data.get("project_name", "").strip()
    description = data.get("description", "").strip()

    completed = clean_tasks(data.get("completed", ""))
    pending = clean_tasks(data.get("pending", ""))
    issues = clean_tasks(data.get("issues", ""))

    if not project_name or not description:
        return jsonify({
            "error": "Project name and description are required."
        }), 400

    report = []

    # Project title
    report.append("PROJECT HANDOVER REPORT")
    report.append("")

    # Project overview
    report.append("PROJECT OVERVIEW")
    report.append(f"Project Name: {project_name}")
    report.append(f"Project Description: {description}")
    report.append("")

    # Completed tasks
    report.append("COMPLETED TASKS")

    if completed:
        for index, task in enumerate(completed, 1):
            report.append(f"{index}. {task}")
    else:
        report.append("Not specified.")

    report.append("")

    # Pending tasks
    report.append("PENDING TASKS")

    if pending:
        for index, task in enumerate(pending, 1):
            report.append(f"{index}. {task}")
    else:
        report.append("Not specified.")

    report.append("")

    # Current issues
    report.append("CURRENT ISSUES")

    if issues:
        for index, issue in enumerate(issues, 1):
            report.append(f"{index}. {issue}")
    else:
        report.append("Not specified.")

    report.append("")

    # Recommended next steps
    report.append("RECOMMENDED NEXT STEPS")

    recommendations = []

    # One recommendation for each pending task
    for task in pending:
        recommendations.append(f"Complete the pending task: {task}.")

    # One recommendation for each current issue
    for issue in issues:
        issue_lower = issue.casefold()

        if "ui alignment" in issue_lower or "layout" in issue_lower:
            recommendation = (
                "Review and correct the user interface layout "
                f"to address: {issue}."
            )

        elif "synchronization" in issue_lower or "sync" in issue_lower:
            recommendation = (
                "Investigate and improve data synchronization "
                f"to address: {issue}."
            )

        elif "performance testing" in issue_lower:
            recommendation = (
                "Complete performance testing and review the results "
                f"to address: {issue}."
            )

        else:
            recommendation = (
                f"Investigate and resolve the following issue: {issue}."
            )

        recommendations.append(recommendation)

    if recommendations:
        for index, recommendation in enumerate(recommendations, 1):
            report.append(f"{index}. {recommendation}")
    else:
        report.append("No next steps specified.")

    final_report = "\n".join(report)

    return jsonify({
        "report": final_report
    })


if __name__ == "__main__":
    app.run(debug=True)
