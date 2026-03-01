from flask import Blueprint, request, jsonify, render_template, send_from_directory
import pandas as pd
import os
from .database import insert_rows, get_all_stats, get_summary_stats, create_dataset, get_datasets, get_latest_dataset_id
from .ai_summary import generate_summary

main_bp = Blueprint('main', __name__)

@main_bp.route("/")
def index():
    return render_template("index.html")

@main_bp.route("/dashboard")
def dashboard():
    dataset_id = request.args.get("dataset_id")
    if not dataset_id:
        dataset_id = get_latest_dataset_id()
    return render_template("dashboard.html", dataset_id=dataset_id)

@main_bp.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400
    file = request.files["file"]
    if not file.filename.endswith(".csv"):
        return jsonify({"error": "Only CSV files are supported"}), 400
    try:
        df = pd.read_csv(file)
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
        required = {"date", "total_revenue", "total_orders"}
        if not required.issubset(set(df.columns)):
            return jsonify({"error": f"Missing required columns: {required - set(df.columns)}"}), 400
        
        dataset_id = create_dataset(file.filename)
        rows = df.where(pd.notnull(df), None).to_dict(orient="records")
        insert_rows(dataset_id, rows)
        return jsonify({"success": True, "rows": len(rows), "dataset_id": dataset_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main_bp.route("/api/history")
def api_history():
    try:
        datasets = get_datasets()
        return jsonify(datasets)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main_bp.route("/api/dashboard/<int:dataset_id>")
def api_dashboard(dataset_id):
    try:
        rows = get_all_stats(dataset_id)
        return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main_bp.route("/api/summary/<int:dataset_id>")
def api_summary(dataset_id):
    try:
        stats = get_summary_stats(dataset_id)
        if not stats:
            return jsonify({"summary": "No data available to summarize."})
        summary = generate_summary(stats)
        return jsonify({"summary": summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main_bp.route("/download/sample")
def download_sample():
    # File is in the root directory (parent of app/)
    root_dir = os.path.dirname(os.path.dirname(__file__))
    return send_from_directory(
        root_dir,
        "sample_restaurant_data.csv",
        as_attachment=True
    )
