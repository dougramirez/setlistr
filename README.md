# Setlistr

Create Apple Music playlists from concert setlists.

## Overview

Setlistr automates playlist creation from concert setlists through a simple interactive workflow:

1. Search setlist.fm for an artist and select from matches
2. Browse recent concerts and select a setlist
3. Search Apple Music for the artist and confirm the match
4. Match each song from the setlist with Apple Music tracks
5. Create a playlist and add all matched songs

Along the way, Setlistr saves the setlist data, artist metadata, and high-resolution artist artwork for future use.

## Prerequisites

- macOS
- Python 3.14+
- Apple Developer Account (free)
- Apple Music subscription
- `uv` package manager

## Setup

### 1. Apple Developer Configuration

See [MUSICKIT_AUTH_SETUP.md](MUSICKIT_AUTH_SETUP.md) for detailed instructions on:
- Creating a MusicKit identifier
- Generating a private key (.p8 file)
- Getting your Team ID and Key ID

### 2. Environment Variables

Create `.env` in the project root:

```bash
APPLE_TEAM_ID=your_team_id
APPLE_KEY_ID=your_key_id
APPLE_PRIVATE_KEY_FILENAME=~/.setlistr/AuthKey_XXXXXXXXXX.p8
APPLE_MUSIC_DEVELOPER_TOKEN=
APPLE_MUSIC_USER_TOKEN=
SETLISTFM_API_KEY=your_setlistfm_api_key
```

Store your private key at `~/.setlistr/AuthKey_XXXXXXXXXX.p8`

### 3. Install Dependencies

```bash
uv sync
```

### 4. Generate Developer Token

```bash
uv run setlistr.py generate-dev-token
```

### 5. Get User Token

**Start HTTP server:**
```bash
python3 -m http.server 8080
```

**Authenticate:**
1. Open `http://localhost:8080/apple_music_auth.html`
2. Paste your developer token
3. Click "Authenticate with Apple Music"
4. Log in with Apple ID
5. Copy the user token
6. Paste into `.env` as `APPLE_MUSIC_USER_TOKEN`

Or run: `uv run setlistr.py login` for guided setup.

## Usage

### Create a Playlist

Run the interactive workflow:

```bash
uv run setlistr.py run
```

This will guide you through:
- Searching for an artist on setlist.fm
- Selecting a concert from recent setlists
- Matching the artist in Apple Music
- Matching each song with Apple Music tracks
- Creating the playlist and adding all songs

### Setup Commands

```bash
# Generate developer token (one-time setup)
uv run setlistr.py generate-dev-token

# Authenticate with Apple Music (one-time setup)
uv run setlistr.py login
```

## What Gets Saved

During the workflow, Setlistr creates and enriches several files:

```
setlists/
└── {Artist}/
    ├── artist.json              # Artist metadata from Apple Music
    ├── artist.jpg               # High-resolution artist artwork (3000x3000)
    └── {YYYYMMDD}/
        └── {Artist}-{Venue}-{Date}.json  # Setlist with matched song data
```

The setlist JSON includes:
- Venue, city, and date information
- Complete song list from the concert
- Apple Music IDs for matched songs
- Song metadata (album, track number, ISRC, duration)

**Note:** Playlist artwork must be set manually in Apple Music using the saved `artist.jpg` file. The Apple Music API does not support programmatic artwork upload.

## Project Structure

```
setlistr/
├── .env                     # Credentials (not in git)
├── apple_tokens.py          # Token management
├── apple_music.py           # Apple Music API integration
├── apple_music_auth.html    # Browser authentication
├── setlistfm.py             # Setlist.fm API integration
├── setlistr.py              # CLI
├── MUSICKIT_AUTH_SETUP.md   # Setup guide
└── README.md                # This file
```

## License

Personal use only.
