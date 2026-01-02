"""
Apple Music API integration.
"""

import os
import json
import httpx
from pathlib import Path
from dotenv import load_dotenv


BASE_URL = "https://api.music.apple.com/v1"


def get_tokens():
    """Load Apple Music tokens from .env file."""
    load_dotenv()
    developer_token = os.getenv('APPLE_MUSIC_DEVELOPER_TOKEN')
    user_token = os.getenv('APPLE_MUSIC_USER_TOKEN')
    return developer_token, user_token


def search_artist(artist_name):
    """Search Apple Music for artist by name."""
    developer_token, user_token = get_tokens()

    headers = {
        'Authorization': f'Bearer {developer_token}',
        'Music-User-Token': user_token
    }

    url = f"{BASE_URL}/catalog/us/search"
    params = {
        'term': artist_name,
        'types': 'artists',
        'limit': 10
    }

    response = httpx.get(url, headers=headers, params=params)
    response.raise_for_status()

    data = response.json()
    return data.get('results', {}).get('artists', {}).get('data', [])


def display_artist_matches(artists):
    """Display numbered list of artist matches."""
    print("\nFound multiple artists:")
    for i, artist in enumerate(artists, 1):
        name = artist['attributes']['name']
        print(f"{i}. {name}")
    print()


def select_artist(artists):
    """Let user select an artist from the list."""
    if not artists:
        return None

    if len(artists) == 1:
        artist = artists[0]
        print(f"Found: {artist['attributes']['name']}")
        return artist

    display_artist_matches(artists)
    choice = input("Select artist number: ").strip()

    try:
        index = int(choice) - 1
        return artists[index]
    except (ValueError, IndexError):
        print("Invalid selection.")
        return None


def get_artist_details(artist_id):
    """Get full artist details from Apple Music by ID."""
    developer_token, user_token = get_tokens()

    headers = {
        'Authorization': f'Bearer {developer_token}',
        'Music-User-Token': user_token
    }

    url = f"{BASE_URL}/catalog/us/artists/{artist_id}"

    response = httpx.get(url, headers=headers)
    response.raise_for_status()

    data = response.json()
    return data['data'][0]


def download_artwork(artwork_url, save_path):
    """Download artist artwork from Apple Music."""
    artwork_url = artwork_url.replace('{w}', '3000').replace('{h}', '3000')

    response = httpx.get(artwork_url)
    response.raise_for_status()

    with open(save_path, 'wb') as f:
        f.write(response.content)


def save_artist_metadata(artist_folder, artist_data):
    """Save artist metadata to artist.json and download artwork."""
    Path(artist_folder).mkdir(parents=True, exist_ok=True)

    attrs = artist_data['attributes']

    metadata = {
        'id': artist_data['id'],
        'name': attrs['name'],
        'url': attrs.get('url', ''),
        'genre': attrs.get('genreNames', []),
        'origin': attrs.get('origin', ''),
        'artwork_url': attrs.get('artwork', {}).get('url', '')
    }

    json_path = Path(artist_folder) / 'artist.json'
    with open(json_path, 'w') as f:
        json.dump(metadata, indent=2, fp=f)

    artwork_url = attrs.get('artwork', {}).get('url')
    if artwork_url:
        artwork_path = Path(artist_folder) / 'artist.jpg'
        download_artwork(artwork_url, artwork_path)
        print(f"✓ Downloaded artist artwork to {artwork_path}")


def search_song(artist_name, song_name):
    """Search Apple Music for a specific song by artist and name."""
    developer_token, user_token = get_tokens()

    headers = {
        'Authorization': f'Bearer {developer_token}',
        'Music-User-Token': user_token
    }

    url = f"{BASE_URL}/catalog/us/search"
    search_term = f"{artist_name} {song_name}"
    params = {
        'term': search_term,
        'types': 'songs',
        'limit': 10
    }

    response = httpx.get(url, headers=headers, params=params)
    response.raise_for_status()

    data = response.json()
    return data.get('results', {}).get('songs', {}).get('data', [])


def display_song_matches(songs, song_name):
    """Display numbered list of song matches."""
    print(f'\nSong: "{song_name}"')
    print(f"Found {len(songs)} matches:\n")

    for i, song in enumerate(songs, 1):
        attrs = song['attributes']
        artist = attrs.get('artistName', 'Unknown')
        album = attrs.get('albumName', 'Unknown')
        release_date = attrs.get('releaseDate', 'Unknown')[:4]
        track_num = attrs.get('trackNumber', 0)
        name = attrs.get('name', 'Unknown')

        print(f"{i}. {artist} - {album} ({release_date}) - Track {track_num} - {name}")

    print(f"\n0. Skip this song")
    print()


def select_song(songs, song_name):
    """Let user select a song from the list."""
    if not songs:
        print(f'\nSong: "{song_name}"')
        print("No matches found. Press any key to continue.")
        input()
        return None

    display_song_matches(songs, song_name)
    choice = input("Select track number: ").strip()

    if choice == '0':
        return None

    try:
        index = int(choice) - 1
        return songs[index]
    except (ValueError, IndexError):
        print("Invalid selection.")
        return None


def update_setlist_with_song(json_path, song_index, song_data):
    """Add Apple Music metadata to a specific song in setlist JSON."""
    with open(json_path, 'r') as f:
        setlist = json.load(f)

    attrs = song_data['attributes']

    setlist['songs'][song_index]['apple_music'] = {
        'id': song_data['id'],
        'artist': attrs.get('artistName', ''),
        'album': attrs.get('albumName', ''),
        'release_date': attrs.get('releaseDate', ''),
        'track_number': attrs.get('trackNumber', 0),
        'track_name': attrs.get('name', ''),
        'duration_ms': attrs.get('durationInMillis', 0),
        'isrc': attrs.get('isrc', ''),
        'content_rating': attrs.get('contentRating', '')
    }

    with open(json_path, 'w') as f:
        json.dump(setlist, f, indent=2)


def process_setlist_songs(json_path):
    """Process all songs in setlist, searching Apple Music for each."""
    with open(json_path, 'r') as f:
        setlist = json.load(f)

    artist_name = setlist['artist']
    songs = setlist['songs']
    total_songs = len(songs)

    print(f"\nProcessing {total_songs} songs for {artist_name}\n")

    for i, song_entry in enumerate(songs):
        song_name = song_entry['song']
        print(f"Song {i + 1} of {total_songs}: {song_name}")

        matches = search_song(artist_name, song_name)
        selected = select_song(matches, song_name)

        if selected:
            update_setlist_with_song(json_path, i, selected)
            print(f"✓ Saved\n")
        else:
            print(f"Skipped\n")

    print(f"✓ Finished processing all songs!")


def generate_playlist_name(json_path):
    """Generate playlist name from setlist data."""
    with open(json_path, 'r') as f:
        setlist = json.load(f)

    artist = setlist['artist']
    venue = setlist['venue']
    date = setlist['date']

    return f"{artist} - {venue} - {date}"


def create_playlist(playlist_name):
    """Create a new playlist in Apple Music.

    Note: Apple Music API limitations:
    - Cannot delete duplicate playlists programmatically
    - Cannot set playlist artwork via API (must be set manually in Apple Music app)
    """
    developer_token, user_token = get_tokens()

    headers = {
        'Authorization': f'Bearer {developer_token}',
        'Music-User-Token': user_token,
        'Content-Type': 'application/json'
    }

    url = f"{BASE_URL}/me/library/playlists"

    data = {
        'attributes': {
            'name': playlist_name,
            'description': f'Created by Setlistr'
        }
    }

    response = httpx.post(url, headers=headers, json=data)
    response.raise_for_status()

    result = response.json()
    playlist_id = result['data'][0]['id']

    return playlist_id


def add_song_to_playlist(playlist_id, song_id):
    """Add a song to a playlist."""
    developer_token, user_token = get_tokens()

    headers = {
        'Authorization': f'Bearer {developer_token}',
        'Music-User-Token': user_token,
        'Content-Type': 'application/json'
    }

    url = f"{BASE_URL}/me/library/playlists/{playlist_id}/tracks"

    data = {
        'data': [
            {
                'id': song_id,
                'type': 'songs'
            }
        ]
    }

    response = httpx.post(url, headers=headers, json=data)
    response.raise_for_status()


def create_playlist_from_setlist(json_path):
    """Create playlist and add all matched songs from setlist."""
    with open(json_path, 'r') as f:
        setlist = json.load(f)

    playlist_name = generate_playlist_name(json_path)
    print(f"\nCreating playlist: {playlist_name}")

    playlist_id = create_playlist(playlist_name)
    print(f"✓ Playlist created (ID: {playlist_id})")

    songs = setlist['songs']
    matched_songs = [s for s in songs if 'apple_music' in s]

    if not matched_songs:
        print("\nNo songs matched with Apple Music.")
        return playlist_id

    print(f"\nAdding {len(matched_songs)} songs to playlist...")

    for i, song in enumerate(matched_songs, 1):
        song_name = song['song']
        song_id = song['apple_music']['id']

        print(f"  {i}/{len(matched_songs)}: {song_name}")
        add_song_to_playlist(playlist_id, song_id)

    print(f"\n✓ Added {len(matched_songs)} songs to playlist!")

    skipped = len(songs) - len(matched_songs)
    if skipped > 0:
        print(f"  ({skipped} songs skipped - not matched)")

    return playlist_id
