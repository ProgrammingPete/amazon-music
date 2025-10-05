#!/usr/bin/env python3
"""
FastAPI server that integrates with the amazon-music library
"""

from fastapi import FastAPI, HTTPException, Header
from typing import Optional
import uvicorn
import os
from amz.api import API

app = FastAPI(title="Amazon Music Integrated API", version="1.0.0")

# Initialize the amazon-music API client
# You need a real Amazon Music token for this to work
AMAZON_API_URL = "https://amazon-music-api.vercel.app"
api_client = None

def get_api_client(token: str):
    """Get or create API client with token"""
    global api_client
    if not api_client:
        api_client = API(AMAZON_API_URL, token)
    return api_client

def verify_token(authorization: Optional[str] = Header(None)):
    """Extract and return token"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid or expired access token")
    return authorization.replace("Bearer ", "")

@app.get("/account")
async def get_account(authorization: Optional[str] = Header(None)):
    token = verify_token(authorization)
    try:
        client = get_api_client(token)
        result = client.get_account_info()
        return result.toDict() if hasattr(result, 'toDict') else dict(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search")
async def search(query: str, type: str = "track", authorization: Optional[str] = Header(None)):
    token = verify_token(authorization)
    try:
        client = get_api_client(token)
        result = client.search(query, type)
        return result.toDict() if hasattr(result, 'toDict') else dict(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/playlist")
async def get_playlist(id: str, authorization: Optional[str] = Header(None)):
    token = verify_token(authorization)
    try:
        client = get_api_client(token)
        result = client.get_playlist(id)
        return result.toDict() if hasattr(result, 'toDict') else dict(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/track")
async def get_track(id: str, authorization: Optional[str] = Header(None)):
    token = verify_token(authorization)
    try:
        client = get_api_client(token)
        result = client.get_track(id)
        return result.toDict() if hasattr(result, 'toDict') else dict(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)