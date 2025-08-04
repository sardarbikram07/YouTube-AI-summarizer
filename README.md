# YouTube AI Summarizer

A FastAPI-based web service that fetches YouTube video transcripts and generates AI-powered summaries using Google's Gemini API.

## Features

- 🎥 Extract transcripts from any YouTube video
- 🤖 Generate intelligent summaries using Google Gemini AI
- 📊 Structured JSON response with topic name and summary
- 🔄 Automatic retry mechanism with exponential backoff
- 🚀 FastAPI-based REST API
- 🔍 Google Search integration for enhanced context

## API Endpoint

### GET /summarize

Summarizes a YouTube video transcript.

**Query Parameters:**
- `url` (required): The YouTube video URL to summarize

**Example Request:**
```
GET /summarize?url=https://www.youtube.com/watch?v=JcxVoV1ah78
```

**Response Format:**
```json
{
  "topic_name": "Name of the topic",
  "topic_summary": "Summary of the video content"
}
```

## Installation

1. Clone the repository:
```bash
git clone https://github.com/sardarbikram07/YouTube-AI-summarizer.git
cd YouTube-AI-summarizer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Create a .env file
echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
```

## Usage

1. Start the server:
```bash
uvicorn app:app --reload
```

2. The API will be available at `http://localhost:8000`

3. Access the interactive API documentation at `http://localhost:8000/docs`

## Environment Variables

- `GEMINI_API_KEY`: Your Google Gemini API key (required)

## Dependencies

- FastAPI
- uvicorn
- youtube-transcript-api
- google-genai
- python-dotenv

## Error Handling

The application includes:
- Automatic retry mechanism for API calls
- Proper error handling for invalid YouTube URLs
- Graceful handling of missing transcripts
- JSON parsing error handling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Author

Bikram Sardar - [GitHub](https://github.com/sardarbikram07) 