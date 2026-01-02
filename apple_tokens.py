"""
Apple MusicKit token management.
"""

import os
import time
import jwt
from pathlib import Path
from dotenv import load_dotenv


def generate_developer_token():
    """Generate MusicKit developer token (JWT)."""
    load_dotenv()

    team_id = os.getenv('APPLE_TEAM_ID')
    key_id = os.getenv('APPLE_KEY_ID')
    key_path = Path(os.getenv('APPLE_PRIVATE_KEY_FILENAME')).expanduser()

    with open(key_path, 'r') as f:
        private_key = f.read()

    current_time = int(time.time())
    expiration_time = current_time + (180 * 24 * 60 * 60)

    headers = {'alg': 'ES256', 'kid': key_id}
    payload = {'iss': team_id, 'iat': current_time, 'exp': expiration_time}

    return jwt.encode(payload, private_key, algorithm='ES256', headers=headers)


def save_developer_token(token):
    """Save developer token to .env file."""
    save_token_to_env('APPLE_MUSIC_DEVELOPER_TOKEN', token)


def check_user_token():
    """Check if user token exists in .env file."""
    load_dotenv()
    return os.getenv('APPLE_MUSIC_USER_TOKEN', '').strip()


def save_user_token(token):
    """Save user token to .env file."""
    save_token_to_env('APPLE_MUSIC_USER_TOKEN', token)


def save_token_to_env(key, value):
    """Save a token to .env file."""
    env_file = Path('.env')

    with open(env_file, 'r') as f:
        lines = f.readlines()

    with open(env_file, 'w') as f:
        for line in lines:
            if line.startswith(f'{key}='):
                f.write(f'{key}={value}\n')
            else:
                f.write(line)
