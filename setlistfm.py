"""
Setlist.fm API integration.
"""

import os
import json
import httpx
from pathlib import Path
from dotenv import load_dotenv


BASE_URL = "https://api.setlist.fm/rest/1.0"


def get_api_key():
    """Get setlist.fm API key from .env file."""
    load_dotenv()
    return os.getenv('SETLISTFM_API_KEY')


def search_artist(artist_name):
    """Search for artist by name."""
    api_key = get_api_key()
    headers = {
        'x-api-key': api_key,
        'Accept': 'application/json'
    }

    url = f"{BASE_URL}/search/artists"
    params = {'artistName': artist_name, 'sort': 'relevance', 'p': 1}

    response = httpx.get(url, headers=headers, params=params)
    response.raise_for_status()

    data = response.json()
    return data.get('artist', [])


def get_recent_setlists(artist_mbid):
    """Get recent setlists for an artist."""
    api_key = get_api_key()
    headers = {
        'x-api-key': api_key,
        'Accept': 'application/json'
    }

    url = f"{BASE_URL}/artist/{artist_mbid}/setlists"

    response = httpx.get(url, headers=headers)
    response.raise_for_status()

    data = response.json()
    return data.get('setlist', [])


def get_setlist_details(setlist_id):
    """Get full setlist details."""
    api_key = get_api_key()
    headers = {
        'x-api-key': api_key,
        'Accept': 'application/json'
    }

    url = f"{BASE_URL}/setlist/{setlist_id}"

    response = httpx.get(url, headers=headers)
    response.raise_for_status()

    return response.json()


def extract_songs(setlist_data):
    """Extract songs from setlist data."""
    songs = []
    artist_name = setlist_data['artist']['name']

    for set_entry in setlist_data.get('sets', {}).get('set', []):
        for song in set_entry.get('song', []):
            songs.append({
                'artist': artist_name,
                'song': song.get('name', '')
            })

    return songs


def sanitize_filename(name):
    """Clean filename by removing invalid characters."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '-')
    return name.strip()


def save_setlist(setlist_data):
    """Save setlist to folder structure."""
    artist_name = setlist_data['artist']['name']
    venue_name = setlist_data['venue']['name']
    date_str = setlist_data['eventDate']

    day, month, year = date_str.split('-')
    date_folder = f"{year}{month}{day}"

    base_path = Path('setlists')
    artist_path = base_path / artist_name
    date_path = artist_path / date_folder
    date_path.mkdir(parents=True, exist_ok=True)

    venue_clean = sanitize_filename(venue_name)
    filename = f"{artist_name}-{venue_clean}-{date_str}.json"
    file_path = date_path / filename

    songs = extract_songs(setlist_data)

    output_data = {
        'artist': artist_name,
        'venue': venue_name,
        'city': setlist_data['venue'].get('city', {}).get('name', ''),
        'date': date_str,
        'songs': songs
    }

    with open(file_path, 'w') as f:
        json.dump(output_data, f, indent=2)

    return file_path


def display_artists(artists):
    """Display numbered list of artists."""
    print("\nFound multiple artists:")
    for i, artist in enumerate(artists, 1):
        print(f"{i}. {artist['name']}")
    print()


def display_setlists(setlists):
    """Display numbered list of setlists."""
    print("\nRecent setlists:")
    for i, setlist in enumerate(setlists, 1):
        artist = setlist['artist']['name']
        venue = setlist['venue']['name']
        city = setlist['venue'].get('city', {}).get('name', 'Unknown')
        date = setlist['eventDate']

        song_count = sum(
            len(s.get('song', []))
            for s in setlist.get('sets', {}).get('set', [])
        )

        print(f"{i}. {venue}, {city} - {date} ({song_count} songs)")
    print()
