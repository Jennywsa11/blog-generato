import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from openai import OpenAI
from pydantic import BaseModel
import requests
from supabase import create_client

load_dotenv(Path(__file__).resolve().parent / ".env")

DISCORD_WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]

app = FastAPI()

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_ANON_KEY"],
)

SUPABASE_TABLE = os.getenv("SUPABASE_TABLE", "Blog Posts")

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])


class Topic(BaseModel):
    topic: str

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
        <body>
            <h1>Blog Generator</h1>
            <input id="topic" placeholder="Enter topic">
            <button onclick="send()">Generate</button>
            <p id="result"></p>

            <script>
            async function send() {
                const topic = document.getElementById("topic").value;

                const res = await fetch("/generate", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({topic: topic})
                });

                const data = await res.json();
                document.getElementById("result").innerText = data.message;
            }
            </script>
        </body>
    </html>
    """

@app.post("/generate")
def generate(data: Topic):
    try:
        topic = data.topic

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": f"Write a full blog post about: {topic}"}
            ]
        )

        blog = response.choices[0].message.content

        # Create HTML
        html_content = f"""
        <html>
        <head><title>{topic}</title></head>
        <body>
        <h1>{topic}</h1>
        <p>{blog}</p>
        </body>
        </html>
        """

        #  Save file
        with open("blog.html", "w", encoding="utf-8") as f:
            f.write(html_content)

        # Send to Discord
        with open("blog.html", "rb") as f:
            requests.post(
                DISCORD_WEBHOOK_URL,
                data={"content": f"New blog: {topic}"},
                files={"file": f}
            )

        # Save to Supabase
        supabase.table(SUPABASE_TABLE).insert({
            "topic": topic,
            "title": topic,
            "content": blog
        }).execute()

        return {"message": blog}

    except Exception as e:
        return {"message": f"Error: {str(e)}"}
