"""
Setlistr - Create Apple Music playlists from concert setlists.
"""

import typer
from pathlib import Path
from apple_tokens import (
    generate_developer_token,
    save_developer_token,
    check_user_token,
    save_user_token,
)
from setlistfm import (
    search_artist,
    get_recent_setlists,
    get_setlist_details,
    save_setlist,
    display_artists,
    display_setlists,
)
from apple_music import (
    search_artist as apple_search_artist,
    select_artist,
    get_artist_details,
    save_artist_metadata,
    process_setlist_songs,
    create_playlist_from_setlist,
)

app = typer.Typer()


def main_workflow():
    """Main workflow: Find setlist, match songs, create playlist."""
    artist = input("Enter artist name: ").strip()

    if not artist:
        print("No artist name provided.")
        return

    print(f"Searching setlist.fm for: {artist}")

    artists = search_artist(artist)

    if not artists:
        print("No artists found on setlist.fm.")
        return

    selected_artist = None
    if len(artists) > 1:
        display_artists(artists)
        choice = input("Select artist number: ").strip()
        try:
            index = int(choice) - 1
            selected_artist = artists[index]
        except (ValueError, IndexError):
            print("Invalid selection.")
            return
    else:
        selected_artist = artists[0]
        print(f"Found: {selected_artist['name']}")

    print(f"\nFetching recent setlists for {selected_artist['name']}...")
    setlists = get_recent_setlists(selected_artist["mbid"])

    if not setlists:
        print("No setlists found.")
        return

    display_setlists(setlists)

    choice = input("Select setlist number: ").strip()
    try:
        index = int(choice) - 1
        selected_setlist = setlists[index]
    except (ValueError, IndexError):
        print("Invalid selection.")
        return

    print(f"\nFetching setlist details...")
    setlist_details = get_setlist_details(selected_setlist["id"])

    file_path = save_setlist(setlist_details)
    print(f"\n✓ Setlist saved to: {file_path}")

    artist_name = setlist_details['artist']['name']
    print(f"\nSearching Apple Music for: {artist_name}")

    apple_artists = apple_search_artist(artist_name)

    if not apple_artists:
        print("No Apple Music artists found.")
        return

    selected_apple_artist = select_artist(apple_artists)

    if not selected_apple_artist:
        print("No artist selected.")
        return

    print(f"\nFetching artist details...")
    artist_details = get_artist_details(selected_apple_artist['id'])

    artist_folder = file_path.parent.parent
    save_artist_metadata(artist_folder, artist_details)

    print(f"✓ Artist metadata saved to: {artist_folder / 'artist.json'}")

    print(f"\n{'=' * 70}")
    print("Matching Songs with Apple Music")
    print(f"{'=' * 70}\n")

    process_setlist_songs(str(file_path))

    print(f"\n{'=' * 70}")
    print("Creating Playlist")
    print(f"{'=' * 70}\n")

    create_playlist_from_setlist(str(file_path))

    print(f"\n{'=' * 70}")
    print("✓ Complete!")
    print(f"{'=' * 70}")
    print("\nYour playlist has been created in Apple Music.")
    print("Open Apple Music to set the playlist artwork using:")
    print(f"  {artist_folder / 'artist.jpg'}")


@app.command()
def run():
    """Create playlist from concert setlist (interactive)"""
    main_workflow()


@app.command()
def generate_dev_token():
    """Generate and save Apple MusicKit developer token"""
    token = generate_developer_token()
    save_developer_token(token)

    print("Developer token generated successfully!")
    print("Token saved to .env file as APPLE_MUSIC_DEVELOPER_TOKEN")
    print(f"\nToken: {token}")


@app.command()
def login():
    """Authenticate with Apple Music to get user token"""
    existing_token = check_user_token()

    if existing_token:
        print("User token already exists in .env file.")
        response = input("Do you want to re-authenticate? (y/n): ")
        if response.lower() != "y":
            print("Keeping existing token.")
            return

    print("\n" + "=" * 70)
    print("Apple Music Authentication")
    print("=" * 70)
    print("\nTo get your user token:")
    print("1. Start HTTP server: python3 -m http.server 8080")
    print("2. Open: http://localhost:8080/apple_music_auth.html")
    print("3. Paste your developer token into the page")
    print("4. Click 'Authenticate with Apple Music'")
    print("5. Log in with your Apple ID")
    print("6. Copy the user token from the page")
    print("7. Paste it below")
    print("\n" + "=" * 70 + "\n")

    user_token = input("Paste your Apple Music user token here: ").strip()

    if not user_token:
        print("No token provided. Exiting.")
        return

    save_user_token(user_token)

    print("\n✓ User token saved successfully to .env file!")
    print(f"  Token: {user_token[:20]}...{user_token[-20:]}")


if __name__ == "__main__":
    app()
