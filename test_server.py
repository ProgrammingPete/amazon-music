#!/usr/bin/env python3
"""
Simple FastAPI test server for Amazon Music API endpoints
"""

from fastapi import FastAPI, HTTPException, Header
from typing import Optional, List
import uvicorn

app = FastAPI(title="Amazon Music Test API", version="1.0.0")

# Mock data
MOCK_TRACKS = [
    {
        "id": "B077F6QG2S",
        "title": "Shape of You",
        "artist": "Ed Sheeran",
        "album": "÷ (Divide)",
        "duration": 233,
        "explicit": False
    },
    {
        "id": "B08XYZ123A",
        "title": "Blinding Lights",
        "artist": "The Weeknd", 
        "album": "After Hours",
        "duration": 200,
        "explicit": False
    }
]

MOCK_PLAYLISTS = [
    {
        "id": "B0FBL3CC8M",
        "name": "My Favorites",
        "description": "My favorite songs",
        "tracks": MOCK_TRACKS
    }
]

def verify_token(authorization: Optional[str] = Header(None)):
    """Simple token verification"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid or expired access token")
    token = authorization.replace("Bearer ", "")
    if not token or token != "test_token_123":
        raise HTTPException(status_code=401, detail="Invalid or expired access token")
    return True

@app.get("/account")
async def get_account(authorization: Optional[str] = Header(None)):
    verify_token(authorization)
    return {
        "user": "test_user",
        "library": {
            "tracks": MOCK_TRACKS
        }
    }

@app.get("/search")
async def search(query: str, type: str = "track", authorization: Optional[str] = Header(None)):
    verify_token(authorization)
    
    if type == "track":
        # Simple search - return tracks that match query
        results = [track for track in MOCK_TRACKS 
                  if query.lower() in track["title"].lower() or 
                     query.lower() in track["artist"].lower()]
        return {"tracks": results}
    
    elif type == "playlist":
        return {"playlists": MOCK_PLAYLISTS}
    
    return {"tracks": [], "playlists": []}

@app.get("/playlist")
async def get_playlist(id: str, authorization: Optional[str] = Header(None)):
    verify_token(authorization)
    
    try:
        playlist = next((p for p in MOCK_PLAYLISTS if p["id"] == id), None)
        if not playlist:
            raise HTTPException(status_code=404, detail="Playlist not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving playlist: {str(e)}")
    
    return playlist

@app.post("/playlist")
async def create_playlist(
    playlist_data: dict,
    authorization: Optional[str] = Header(None)
):
    verify_token(authorization)
    
    new_playlist = {
        "id": f"NEW_{len(MOCK_PLAYLISTS)}",
        "name": playlist_data.get("name", "New Playlist"),
        "description": playlist_data.get("description", ""),
        "tracks": playlist_data.get("tracks", [])
    }
    
    MOCK_PLAYLISTS.append(new_playlist)
    return {"id": new_playlist["id"]}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)