from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import base64
from core.models import User
from decouple import config
from email.utils import parsedate_to_datetime
from datetime import timezone, datetime
import pytz

# Make sure this points to your actual utility function
from core.utils.clean_html_tags import html_to_clean_text


def fetch_flipkart_emails_for_user(user_id):
    """
    Fetch Flipkart emails for a Google-authenticated user.
    
    Args:
        user_id (int): ID of the User
    
    Returns:
        list: List of cleaned text bodies with their sent timestamps
    """
    try:
        # --- Get user ---
        user = User.objects.get(id=user_id)
        if not user.is_google_authenticated:
            raise ValueError("User is not Google authenticated")

        # --- Build Gmail API credentials ---
        creds = Credentials(
            token=user.google_access_token,
            refresh_token=user.google_refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=config('GOOGLE_CLIENT_ID'),
            client_secret=config('GOOGLE_CLIENT_SECRET')
        )

        # --- Flipkart sender addresses ---
        flipkart_senders = [
            "noreply@ncb.flipkart.com",
            "noreply@nct.flipkart.com",
            "no-reply@nct.flipkart.com",
            "no-reply@ncb.flipkart.com",
            "abelabr321@gmail.com",
            "ameesha468@gmail.com"
        ]
        query = "from:(" + " OR ".join(flipkart_senders) + ")"

        # --- Build Gmail service ---
        service = build("gmail", "v1", credentials=creds)
        results = service.users().messages().list(userId='me', q=query).execute()
        messages = results.get('messages', [])

        emails_data = []

        if len(messages)>0:
            for msg in messages:
                msg_data = service.users().messages().get(
                    userId='me', id=msg['id']
                ).execute()
                payload = msg_data.get('payload', {})
                parts = payload.get('parts', [])
                body_data = None
                headers=payload['headers']
                date_header = next((h['value'] for h in headers if h['name'].lower() == 'date'), None)

                try:
                    msg_datetime = parsedate_to_datetime(date_header)
                except Exception:
                    continue

                latest_timestamp = user.last_mail_checked

                if latest_timestamp is None:
                    latest_timestamp = datetime(1970, 1, 1, tzinfo=timezone.utc)
                    user.last_mail_checked = latest_timestamp
                    user.save()
                
                ist = pytz.timezone('Asia/Kolkata')

                latest_timestamp =latest_timestamp.astimezone(ist)
                
                if msg_datetime <= latest_timestamp:
                    continue
                
                for part in parts:
                    if part.get('mimeType') == 'text/html':
                        body_data = part['body'].get('data')
                        break
                
                if body_data:
                    decoded_body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                    email_bodies.append(decoded_body)

            emails_data.append({
                "body": clean_text,
                "sent_time": msg_datetime.isoformat()
            })

        return emails_data

    except User.DoesNotExist:
        raise ValueError("User not found")
    except Exception as e:
        raise e
