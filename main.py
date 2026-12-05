
from fastapi import FastAPI, Query
from google_trends import get_trending_keywords
from youtube_trends import get_youtube_trending_videos

from openai import OpenAI
from dotenv import load_dotenv

import os

# Load environment variables
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError(
        "OpenAI API Key is missing! Check your .env file."
    )

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

app = FastAPI()


@app.get("/generate_ideas/")
def generate_video_ideas(
    topic: str = Query(..., title="Topic"),
    audience: str = Query("Beginners", title="Target Audience"),
    region: str = Query("US", title="Region")
):

    try:
        # Fetch Google trending keywords
        trending_keywords = get_trending_keywords(topic)

        if not trending_keywords:
            trending_keywords = [
                "No trending keywords found"
            ]

        # Fetch YouTube trending videos
        trending_videos = get_youtube_trending_videos(
            topic, region
        )

        if not trending_videos:
            trending_videos = [
                {
                    "title": "No trending videos found",
                    "url": "#"
                }
            ]

        # Generate prompt
        prompt = f"""
        Generate 5 engaging YouTube video ideas about
        '{topic}' for '{audience}'.

        Trending keywords:
        {', '.join(trending_keywords)}

        Trending YouTube videos:
        {', '.join([video['title'] for video in trending_videos])}

        Provide SEO-friendly titles and descriptions.
        """

        # OpenAI API call
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert YouTube content strategist."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7
        )

        ideas = response.choices[0].message.content or ""

    except Exception as e:
        print("ERROR:", type(e).__name__, str(e))
        ideas = f"OpenAI/API Error: {str(e)}"

        trending_keywords = locals().get(
            "trending_keywords", []
        )
        trending_videos = locals().get(
            "trending_videos", []
        )

    return {
        "trending_keywords": trending_keywords,
        "trending_videos": trending_videos,
        "ideas": ideas
    }
