from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserSerializer, OrderSerializer
from .models import User, Order
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import redirect
import urllib.parse
from decouple import config
from .models import User
import requests
       
class AddUserView(APIView):
    """
    API endpoint for adding a new user with name and email
    """
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": f"User {serializer.validated_data['name']} created successfully"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self,request):
        users = User.objects.all()
        serializer = UserSerializer(users,many=True)
        
        return Response(serializer.data)

class GoogleAuthInitView(APIView):
    """
    API Endpoint for initiating the google authentication and returning the link
    """
    def get(self, request, id):
        
        GOOGLE_CLIENT_ID = config('GOOGLE_CLIENT_ID')
        GOOGLE_REDIRECT_URI = config('GOOGLE_REDIRECT_URI')
        GOOGLE_SCOPE = config('GOOGLE_SCOPE')
        
        params = {
            "client_id": GOOGLE_CLIENT_ID,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": GOOGLE_SCOPE,
            "access_type": "offline",
            "prompt": "consent",
            "state": str(id)
        }
        url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)
        return redirect(url)

class GoogleAuthCallbackView(APIView):
    """
    API Endpoint for getting the tokens by exchanging the code and data
    """
    def get(self, request):
        
        GOOGLE_CLIENT_SECRET = config('GOOGLE_CLIENT_SECRET')
        GOOGLE_TOKEN_URL = config('GOOGLE_TOKEN_URL')
        GOOGLE_CLIENT_ID = config('GOOGLE_CLIENT_ID')
        GOOGLE_REDIRECT_URI = config('GOOGLE_REDIRECT_URI')
        
        code = request.GET.get("code")
        user_id = request.GET.get("state")
        
        if not code or not user_id:
            return Response({"error":"Both code and the user id is required"},status=status.HTTP_404_NOT_FOUND)

        data = {
            "code": code,
            "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        response = requests.post(GOOGLE_TOKEN_URL, data=data)
        
        if response.status_code != 200:
            return Response({"error": "Failed to get token"}, status=400)

        tokens = response.json()
        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")

        userinfo_response = requests.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        google_user_info = userinfo_response.json()
        google_email = google_user_info.get("email")
                
        user = User.objects.get(id=user_id)
        
        if google_email != user.email:
            frontend_url = f"http://localhost:3000/?error=wrong_email"
            return redirect(frontend_url)
        
        user.is_google_authenticated = True
        user.google_access_token = access_token
        user.google_refresh_token = refresh_token

        user.save()
        
        frontend_url = f"http://localhost:3000/orders/{user.id}"

        return redirect(frontend_url) 

class OrderListAPIView(APIView):
    def get(self, request):
        user_id = request.GET.get("user_id")
        orders = Order.objects.filter(user__id=user_id).prefetch_related('products')
        serializer = OrderSerializer(orders, many=True)
        return Response({"orders": serializer.data})






























































































































































































































































from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from email.utils import parsedate_to_datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from decouple import config
from datetime import datetime, timezone
from core.models import User
import base64
import pytz
from bs4 import BeautifulSoup


class FetchFlipkartEmailsView(APIView):
    """
    Fetch Flipkart emails for a Google-authenticated user via Gmail API.
    Returns a list of cleaned HTML bodies with their sent timestamps.
    """

    def get(self, request, id):
        try:
            # --- Get user ---
            user = User.objects.get(id=id)
            if not user.is_google_authenticated:
                return Response(
                    {"error": "User is not Google authenticated"},
                    status=status.HTTP_403_FORBIDDEN
                )

            # --- Gmail API credentials ---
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
                "no-reply@ncb.flipkart.com"
            ]
            query = "from:(" + " OR ".join(flipkart_senders) + ")"

            # --- Gmail service ---
            service = build("gmail", "v1", credentials=creds)
            results = service.users().messages().list(userId='me', q=query).execute()
            messages = results.get('messages', [])
            emails_data = []

            if not messages:
                return Response({
                    "message_count": 0,
                    "emails": []
                })

            # --- Last checked timestamp ---
            latest_timestamp = user.last_mail_checked or datetime(1970, 1, 1, tzinfo=timezone.utc)
            ist = pytz.timezone('Asia/Kolkata')
            latest_timestamp_ist = latest_timestamp.astimezone(ist)

            # --- Loop through messages ---
            for msg in messages:
                msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
                payload = msg_data.get('payload', {})
                parts = payload.get('parts', [])
                headers = payload.get('headers', [])

                # --- Extract sent time ---
                date_header = next((h['value'] for h in headers if h['name'].lower() == 'date'), None)
                if not date_header:
                    continue

                try:
                    msg_datetime = parsedate_to_datetime(date_header).astimezone(ist)
                except Exception:
                    continue

                # Skip emails older than last checked
                # if msg_datetime <= latest_timestamp_ist:
                #     continue

                # --- Extract HTML body ---
                body_data = None
                for part in parts:
                    if part.get('mimeType') == 'text/html':
                        body_data = part['body'].get('data')
                        break
                if not body_data:
                    continue

                decoded_body = base64.urlsafe_b64decode(body_data).decode('utf-8')

                # --- Clean HTML with BeautifulSoup ---
                soup = BeautifulSoup(decoded_body, 'html.parser')
                for script_or_style in soup(["script", "style"]):
                    script_or_style.decompose()
                clean_html = str(soup)

                emails_data.append({
                    "body": clean_html,
                    "sent_time": msg_datetime.isoformat()
                })

            # --- Update user's last_mail_checked ---
            if emails_data:
                most_recent = max(e['sent_time'] for e in emails_data)
                user.last_mail_checked = datetime.fromisoformat(most_recent)
                user.save()

            return Response({
                "message_count": len(emails_data),
                "emails": emails_data
            }, status=status.HTTP_200_OK)

        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


from rest_framework.views import APIView
from rest_framework.response import Response
from bs4 import BeautifulSoup
import re
from datetime import datetime
from decimal import Decimal
from core.models import Order


class ParseFlipkartEmailsView(APIView):
    """
    Parse Flipkart order emails and extract structured order details.
    """

    def post(self, request):
        emails = request.data.get("emails", [])
        if not emails:
            return Response({"error": "No emails provided"}, status=400)

        parsed_orders = []

        for email_data in emails:
            try:
                html_content = email_data.get('body')
                sent_time = email_data.get('sent_time')
                if isinstance(sent_time, str):
                    sent_time = datetime.fromisoformat(sent_time)

                soup = BeautifulSoup(html_content, "html.parser")
                text = soup.get_text(separator="\n").strip()

                # --- Determine order status ---
                status_text = "Unknown"
                if "Order Placed" in text or "Your order has been successfully placed" in text:
                    status_text = "Confirmed"
                elif "Item Cancelled" in text or "has been cancelled" in text:
                    status_text = "Cancelled"
                elif "order have been shipped" in text:
                    status_text = "Shipped"
                elif "order has been delivered" in text or "An item has been delivered" in text:
                    status_text = "Delivered"

                # --- Extract order info ---
                order_id = None
                order_date = None
                expected_delivery_date = None
                actual_delivery_date = None

                # --- Order ID and dates ---
                order_id_match = re.search(r"OD\d+", text)
                order_id = order_id_match.group(0) if order_id_match else None

                order_date_match = re.search(r"Order placed on\s*([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})", text)
                if order_date_match:
                    order_date = datetime.strptime(order_date_match.group(1), "%b %d, %Y")

                delivery_date_match = re.search(r"Delivery\s*by\s*[\w,]*\s*(\w{3,9}\s*\d{1,2},\s*\d{4})", text)
                if delivery_date_match:
                    expected_delivery_date = datetime.strptime(delivery_date_match.group(1), "%b %d, %Y")

                if status_text == "Delivered" and sent_time:
                    actual_delivery_date = sent_time

                # --- Extract products ---
                products = []
                p_tags = soup.find_all("p")
                i = 0
                while i < len(p_tags):
                    p_text = p_tags[i].get_text(" ", strip=True)
                    price_match = re.search(r"₨\.?\s*([\d,]+\.?\d*)", p_text)

                    if price_match:
                        price = Decimal(price_match.group(1).replace(',', ''))
                        product_name = re.sub(r"₨\.?\s*[\d,]+", "", p_text).strip()

                        if product_name and "Amount Payable" not in product_name and "Item(s) total" not in product_name:
                            quantity = 0
                            for j in range(1, 3):
                                if i + j < len(p_tags):
                                    next_text = p_tags[i + j].get_text(" ", strip=True)
                                    qty_match = re.search(r"Qty:\s*(\d+)", next_text)
                                    if qty_match:
                                        quantity = int(qty_match.group(1))
                                        break

                            products.append({
                                "product_name": product_name,
                                "price": price,
                                "quantity": quantity
                            })
                    i += 1

                # --- Extract seller ---
                seller_match = re.search(r"Seller:\s*([\w\d\s]+)", text)
                seller = seller_match.group(1).strip() if seller_match else None

                # --- Compute total amount ---
                amount_match = re.search(r'Amount Payable.*?₨\.?\s*([\d,]+)', text, re.IGNORECASE | re.DOTALL)
                total_amount = Decimal(amount_match.group(1).replace(',', '')) if amount_match else None

                parsed_orders.append({
                    "order_id": order_id,
                    "status": status_text,
                    "order_date": order_date,
                    "products": products,
                    "total_amount": total_amount,
                    "seller": seller,
                    "expected_delivery_date": expected_delivery_date,
                    "actual_delivery_date": actual_delivery_date
                })

                # --- Handle cancelled separately ---
                if status_text == "Cancelled" and not order_id:
                    parsed_orders[-1]["order_id"] = None

            except Exception as e:
                parsed_orders.append({"error": str(e)})

        return Response({
            "parsed_count": len(parsed_orders),
            "orders": parsed_orders
        }, status=200)
