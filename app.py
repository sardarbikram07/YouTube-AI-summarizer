import os
import json
import time
from youtube_transcript_api import YouTubeTranscriptApi
from google import genai
from google.genai import types
from fastapi import FastAPI, HTTPException, Query 

app = FastAPI(
    title="YouTube Transcript Summarizer",
    description="API to fetch YouTube video transcripts and summarize them using Google Gemini.",
    version="1.0.0"
)


try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  

def get_gemini_summary(transcript_text: str, max_retries: int = 5, initial_delay: int = 1):
    """
    Call Gemini API to get a summary of the transcript with exponential backoff.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set.")

    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-pro" 
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=f"""{transcript_text}

based on the above youtube transcription return me a brief summary of the topic in below json format only

{{
"topic_name": "name of the topic",
"topic_summary": "summary of the topic"
}}
"""),
            ],
        ),
    ]
    
    tools = [
        types.Tool(googleSearch=types.GoogleSearch()),
    ]
    
    generate_content_config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_budget=-1,
        ),
        tools=tools,
    )

    for attempt in range(max_retries):
        try:
            print(f"Attempt {attempt + 1}/{max_retries} to call Gemini API...")
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=generate_content_config,
            )
            
            if response.candidates and response.candidates[0].content and response.candidates[0].content.parts:
                return response.text
            else:
                print(f"Gemini API response did not contain expected content on attempt {attempt + 1}.")
                raise ValueError("Unexpected API response structure from Gemini.")

        except Exception as e:
            print(f"Error calling Gemini API on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                delay = initial_delay * (2 ** attempt)
                print(f"Retrying in {delay:.2f} seconds...")
                time.sleep(delay)
            else:
                print("Max retries reached. Failed to get summary from Gemini API.")
                return None
    return None

def extract_youtube_id(url: str) -> str:
    """
    Extract YouTube video ID from a URL.
    """
    if "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    elif "youtube.com/watch?v=" in url:
        return url.split("v=")[1].split("&")[0]
    else:
        raise ValueError("Invalid YouTube URL format.")

@app.get("/summarize")
async def summarize_youtube_video(url: str = Query(..., description="The YouTube video URL to summarize.")):
    """
    Endpoint to summarize a YouTube video transcript.
    Expects the URL as a query parameter.
    Example: /summarize?url=https://www.youtube.com/watch?v=JcxVoV1ah78
    """
   
    if not os.environ.get("GEMINI_API_KEY"):
        os.environ["GEMINI_API_KEY"] = "AIzaSyBdTUTNQ_K74nj-Sp08vDw6bXlBOifPLg4" 
        print("Using hardcoded API key (for demonstration/local testing)...")

    try:
        video_id = extract_youtube_id(url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    ytt_api = YouTubeTranscriptApi()

    try:
        print(f"Fetching YouTube transcript for video ID: {video_id}...")
        fetched_transcript = ytt_api.fetch(video_id)
        
        transcript_text = ""
        for snippet in fetched_transcript:
            transcript_text += f"{snippet.start:.2f}s: {snippet.text}\n"
        
        print("Transcript fetched successfully!")
        
        print("\n=== CALLING GEMINI API FOR SUMMARY ===")
        summary_response = get_gemini_summary(transcript_text)
        
        if summary_response:
            try:
                # Find JSON in the response
                json_start = summary_response.find('{')
                json_end = summary_response.rfind('}') + 1
                
                if json_start != -1 and json_end != 0:
                    json_str = summary_response[json_start:json_end]
                    summary_data = json.loads(json_str)
                    return summary_data
                else:
                    raise HTTPException(status_code=500, detail="Could not extract valid JSON from Gemini response.")
                    
            except json.JSONDecodeError as e:
                raise HTTPException(status_code=500, detail=f"Error parsing JSON from Gemini response: {e}. Raw response: {summary_response}")
        else:
            raise HTTPException(status_code=500, detail="Failed to get summary from Gemini API after multiple retries.")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {e}. Make sure the video ID is correct and the video has transcripts available.")


#uvicorn app:app --reload
#summarize?url=
