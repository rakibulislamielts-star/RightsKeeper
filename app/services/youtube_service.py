from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from app.core.config import settings
from typing import List, Dict, Any

def search_videos(query: str, max_results: int = 10) -> List[Dict[str, Any]]:
    """
    Searches for videos on YouTube matching the query.
    
    Args:
        query: The search term.
        max_results: Maximum number of results to return (default 10).
        
    Returns:
        A list of dictionaries containing video details.
        
    Raises:
        ValueError: If YOUTUBE_API_KEY is not set.
        HttpError: If the Google API request fails.
    """
    if settings.USE_MOCK_DATA:
        return search_videos_mock(query, max_results)

    if not settings.YOUTUBE_API_KEY:
        raise ValueError("YOUTUBE_API_KEY is not set in environment variables")

    try:
        youtube = build('youtube', 'v3', developerKey=settings.YOUTUBE_API_KEY)

        request = youtube.search().list(
            part='snippet',
            q=query,
            type='video',
            maxResults=max_results
        )
        response = request.execute()

        results = []
        for item in response.get('items', []):
            snippet = item['snippet']
            video_data = {
                'title': snippet['title'],
                'video_id': item['id']['videoId'],
                'channel_title': snippet['channelTitle'],
                'thumbnail_url': snippet['thumbnails']['high']['url']
            }
            results.append(video_data)
        
        return results

    except HttpError as e:
        # Log the error in a real production app
        print(f"An error occurred: {e}")
        raise

def search_videos_mock(query: str, max_results: int = 10) -> List[Dict[str, Any]]:
    """
    Returns mock YouTube search results for development/testing.
    """
    print(f"Returning mock results for query: {query}")
    mock_data = [
        {
            'title': f"Amazing Spiderman Full Movie {query}",
            'video_id': "mock_vid_1",
            'channel_title': "MoviePirate",
            'thumbnail_url': "https://example.com/thumb1.jpg"
        },
        {
            'title': f"{query} Official Video",
            'video_id': "mock_vid_2",
            'channel_title': "ArtistVEVO",
            'thumbnail_url': "https://example.com/thumb2.jpg"
        },
        {
            'title': f"My Review of {query}",
            'video_id': "mock_vid_3",
            'channel_title': "Reviewer007",
            'thumbnail_url': "https://example.com/thumb3.jpg"
        }
    ]
    # Repeat mock data to fill max_results if needed
    results = (mock_data * (max_results // len(mock_data) + 1))[:max_results]
    return results

def get_video_details(video_url: str) -> Dict[str, Any]:
    """
    Fetches details (title, thumbnail) for a specific video URL.
    """
    if "mock" in video_url or settings.USE_MOCK_DATA:
        return {
            'title': "Mock Original Video",
            'thumbnail_url': "https://example.com/original_thumb.jpg",
            'video_id': "mock_original_1"
        }

    # Extract Video ID (simple logic)
    import urllib.parse
    parsed = urllib.parse.urlparse(video_url)
    video_id = None
    if parsed.query:
        video_id = urllib.parse.parse_qs(parsed.query).get("v", [None])[0]
    
    if not video_id:
        # Handle youtu.be/ID format
        if "youtu.be" in parsed.netloc:
             video_id = parsed.path.lstrip("/")
    
    if not video_id:
         raise ValueError("Invalid YouTube URL")

    if not settings.YOUTUBE_API_KEY:
         raise ValueError("YOUTUBE_API_KEY is missing")

    try:
        youtube = build('youtube', 'v3', developerKey=settings.YOUTUBE_API_KEY)
        request = youtube.videos().list(
            part="snippet",
            id=video_id
        )
        response = request.execute()
        
        if not response['items']:
             raise ValueError("Video not found")

        snippet = response['items'][0]['snippet']
        return {
            'title': snippet['title'],
            'thumbnail_url': snippet['thumbnails']['high']['url'],
            'video_id': video_id
        }
    except HttpError as e:
        print(f"Error fetching video details: {e}")
        raise

