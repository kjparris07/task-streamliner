import os
import json
from flask import Flask, render_template, request
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
    )

@app.route("/", methods=["GET", "POST"])
def home():
    script_output = ""
    explanation = ""

    if request.method == "POST":
        task = request.form["task"]
        os_type = request.form["os"]

        prompt = f"""
        You are an AI assistant that generates automation scripts.

        Task:
        Generate a safe, well-commented Python script that automates this user request:
        '{task}'

        The user is using {os_type}.

        Output Requirements:
        - Return your response **only** as valid JSON.
        - The JSON must have exactly these two keys:
        1. "script" — the full Python script as a string (use \\n for line breaks).
        2. "explanation" — a short paragraph explaining what the script does.
        - Do not include any text outside of the JSON.
        - Do not wrap the JSON in code fences (no ```json or ```).
        - The script must not execute or delete files; it should be safe to review only.
        - Use only standard Python libraries or OS-appropriate commands.
        """

        response = client.chat.completions.create(
            model="mistralai/mistral-7b-instruct:free",
            messages=[{"role":"user", "content": prompt}]
        )

        raw_content = response.choices[0].message.content.strip()

        try:
            result = json.loads(raw_content)
            script_output = result.get("script","")
            explanation = result.get("explanation","")
    
        except json.JSONDecodeError:
            try:
                modified = raw_content.replace("<s> ","").strip("`").replace("json\n","")
                print(modified)
                result = json.loads(modified)
                script_output = result.get("script","")
                explanation = result.get("explanation","")
            except json.JSONDecodeError:
                script_output = raw_content
                explanation = ""

    return render_template("index.html",
                           script_output=script_output,
                           explanation=explanation)

if __name__ == "__main__":
    app.run()