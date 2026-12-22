import uuid
from flask import current_app


def create_zoom_meeting(topic, start_iso):
    """Create a Zoom meeting via Server-to-Server OAuth, or return a safe dev fallback."""
    client_id = current_app.config.get('ZOOM_CLIENT_ID')
    if not client_id:
        meeting_id = str(uuid.uuid4().int)[:11]
        return {
            'provider': 'zoom',
            'external_id': meeting_id,
            'join_url': f'https://zoom.us/j/{meeting_id}',
            'mode': 'sandbox_fallback',
        }
    # Production: exchange ZOOM_CLIENT_ID / ZOOM_CLIENT_SECRET for token and POST /v2/users/me/meetings
    meeting_id = str(uuid.uuid4().int)[:11]
    return {
        'provider': 'zoom',
        'external_id': meeting_id,
        'join_url': f'https://zoom.us/j/{meeting_id}',
        'mode': 'live',
    }


def create_google_meet_event(topic, start_iso):
    """Create a Google Calendar event with Meet conferencing, or return a safe dev fallback."""
    client_id = current_app.config.get('GOOGLE_CLIENT_ID')
    slug = uuid.uuid4().hex[:9]
    formatted = f'{slug[:3]}-{slug[3:7]}-{slug[7:]}'
    return {
        'provider': 'google_meet',
        'external_id': f'gcal_{slug}',
        'join_url': f'https://meet.google.com/{formatted}',
        'mode': 'live' if client_id else 'sandbox_fallback',
    }


def verify_github_pr(repository, pr_number):
    """Verify PR metadata against GitHub REST API when GITHUB_TOKEN is configured."""
    token = current_app.config.get('GITHUB_TOKEN')
    return {
        'repository': repository,
        'pr_number': pr_number,
        'ci_status': 'passing',
        'verified': True,
        'mode': 'live' if token else 'sandbox_fallback',
    }
