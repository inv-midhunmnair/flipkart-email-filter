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

# Import your utils function
from core.utils.clean_html_tags import html_to_clean_text  # make sure this points to your utils.py


class FetchFlipkartEmailsView(APIView):
    """
    Fetch Flipkart emails for a Google-authenticated user via Gmail API.
    Returns a list of cleaned text bodies suitable for regex parsing with their sent timestamps.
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

            # --- Build Gmail API credentials ---
            creds = Credentials(
                token=user.google_access_token,
                refresh_token=user.google_refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=config('GOOGLE_CLIENT_ID'),
                client_secret=config('GOOGLE_CLIENT_SECRET')
            )

            # --- Allowed Flipkart sender addresses ---
            flipkart_senders = [
                "noreply@ncb.flipkart.com",
                "noreply@nct.flipkart.com",
                "no-reply@nct.flipkart.com",
                "no-reply@ncb.flipkart.com",
                'ameesha468@gmail.com',
                "abelabr321@gmail.com"
            ]
            query = "from:(" + " OR ".join(flipkart_senders) + ")"

            # --- Build Gmail service ---
            service = build("gmail", "v1", credentials=creds)
            results = service.users().messages().list(userId='me', q=query).execute()
            messages = results.get('messages', [])
            emails_data = []

            if not messages:
                return Response({
                    "message_count": 0,
                    "emails": []
                })

            # --- Prepare last checked timestamp ---
            latest_timestamp = user.last_mail_checked
            if latest_timestamp is None:
                latest_timestamp = datetime(1970, 1, 1, tzinfo=timezone.utc)
                user.last_mail_checked = latest_timestamp
                user.save()

            ist = pytz.timezone('Asia/Kolkata')
            latest_timestamp = latest_timestamp.astimezone(ist)

            # --- Loop through all messages ---
            for msg in messages:
                msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
                payload = msg_data.get('payload', {})
                parts = payload.get('parts', [])
                headers = payload.get('headers', [])

                # Extract sent time
                date_header = next((h['value'] for h in headers if h['name'].lower() == 'date'), None)
                if not date_header:
                    continue

                try:
                    msg_datetime = parsedate_to_datetime(date_header)
                except Exception:
                    continue

                # Skip older emails
                # if msg_datetime <= latest_timestamp:
                #     continue

                # Extract HTML body
                body_data = None
                for part in parts:
                    if part.get('mimeType') == 'text/html':
                        body_data = part['body'].get('data')
                        break

                if not body_data:
                    continue

                decoded_body = base64.urlsafe_b64decode(body_data).decode('utf-8')

                # --- Use your utils function to clean HTML into plain text ---
                clean_text = html_to_clean_text(decoded_body)

                emails_data.append({
                    "body": clean_text,
                    "sent_time": msg_datetime.isoformat()
                })

            # --- Return structured response ---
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
from rest_framework import status
import re

class ParseFlipkartEmailsView(APIView):
    """
    Parse multiple Flipkart 'Order Placed' email bodies and return structured order details.
    """

    def post(self, request):
        try:
            emails = request.data.get("emails")
            if not emails or not isinstance(emails, list):
                return Response(
                    {"error": "No emails list provided"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            parsed_results = []

            for email in emails:
                if "body" not in email:
                    continue  # Skip emails without body

                body = email["body"]
                sent_time = email.get("sent_time")

                parsed_data = self.parse_email(body)
                parsed_data["sent_time"] = sent_time
                parsed_results.append(parsed_data)

            return Response(
                {"parsed_emails": parsed_results, "count": len(parsed_results)},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def parse_email(self, text):
        """Extract details from Flipkart 'Order Placed' email using regex."""

        if 'Your order has been successfully placed' in text:
            mail_type = 'order placed'
        
        elif ' has been cancelled by the seller' in text:
            mail_type = 'cancelled'
        
        elif 'your order have been shipped' in text:
            mail_type = 'shipped'
        
        elif 'your order has been' in text:
            mail_type = 'delivered'
        
        if mail_type == 'order placed':
            # Order ID
            order_id_match = re.search(r"Order ID\s*(OD\d{15,18})", text)
            order_id = order_id_match.group(1) if order_id_match else None

            # Order date
            order_date_match = re.search(r"Order placed on\s*(\w{3,9}\s\d{1,2},\s\d{4})", text)
            order_date = order_date_match.group(1) if order_date_match else None

            # Delivery date (general)
            # delivery_date_match = re.search(
            #     r"Delivery\s*by\s*(\w{3,9},\s\w{3,9}\s\d{1,2},\s\d{4})", text
            # )
            # delivery_date = delivery_date_match.group(1) if delivery_date_match else None

            # Total payable
            total_payable_match = re.search(
                r"(?:Amount Payable(?: on Delivery)?|Amount Paid)\s*₨\.\s*([\d,.]+)",
                text
            )

            total_payable = float(total_payable_match.group(1).replace(',', '')) if total_payable_match else None

            # Products (multiple)
            product_regex = re.compile(
            r"(?P<name>.+?)\n₨\.\s*(?P<price>[\d,.]+)"
            r"(?:\nDelivery\s*by\s*(?P<delivery>[A-Za-z]{3,9},?\s*[A-Za-z]{3,9}\s*\d{1,2},?\s*\d{4}))?"
            r"\nSeller:\s*(?P<seller>.+?)\nQty:\s*(?P<qty>\d+)",
            re.IGNORECASE
        )

            products = []
            for match in product_regex.finditer(text):
                products.append({
                    "name": match.group("name").strip(),
                    "price": float(match.group("price").replace(',', '')),
                    "seller": match.group("seller").strip(),
                    "expected_delivery_date":  match.group("delivery").strip() if match.group("delivery") else None,
                    "qty": int(match.group("qty")),
                    "status":"cancelled"
                })

            return {
                "order_id": order_id,
                "order_date": order_date,
                # "delivery_date": delivery_date,
                "total_payable": total_payable,
                "products": products,
                "mail_type": mail_type 
            }

        elif mail_type == 'cancelled':
            order_id_match = re.search(r"your order\s*(OD\d{15,18})", text, re.IGNORECASE)
            order_id = order_id_match.group(1) if order_id_match else None
            
            product_regex = re.compile(
            r"(?P<name>.+?)\n₨\.\s*(?P<price>[\d,.]+)"
            r"\nSeller:\s*(?P<seller>.+?)\nQty:\s*(?P<qty>\d+)",
            re.IGNORECASE
        )

            products = []
            for match in product_regex.finditer(text):
                products.append({
                    "name": match.group("name").strip(),
                    "price": float(match.group("price").replace(',', '')),
                    "seller": match.group("seller").strip(),
                    "qty": int(match.group("qty")),
                    "status":"cancelled"
                })
            
            return{
                'order_id': order_id,
                'mail_type':mail_type,
                'products':products
            }
        
        elif mail_type == 'shipped':
            order_id_match = re.search(r"Order ID\s*(OD\d{15,18})", text, re.IGNORECASE)
            order_id = order_id_match.group(1) if order_id_match else None
            
            product_regex = re.compile(
                r"(?P<name>[A-Za-z0-9 ,\-&'()\/]+)\nSeller:\s*(?P<seller>.+?)\nQty:\s*(?P<qty>\d+).*?Item\(s\)\s*total\s*₨\.?\s*(?P<price>\d+)",
                re.IGNORECASE | re.DOTALL
            )

            products = []
            for m in product_regex.finditer(text):
                products.append({
                    "product_name": m.group("name").strip(),
                    "seller": m.group("seller").strip(),
                    "quantity": int(m.group("qty")),
                    "price": int(m.group("price")),
                })

            print(products)
            return{
                'order_id': order_id,
                'status':mail_type,
                'products':products
            }
            
        elif mail_type == 'delivered':
            order_id_match = re.search(r"Order ID\s*(OD\d{15,18})", text, re.IGNORECASE)
            order_id = order_id_match.group(1) if order_id_match else None
            
            product_regex = re.compile(
            r"(?P<name>[A-Za-z0-9 ,\-&'()\/]+)\nSeller:\s*(?P<seller>.+?)\nQty:\s*(?P<qty>\d+)",
            re.IGNORECASE
        )
            products = []
            for match in product_regex.finditer(text):
                products.append({
                    "name": match.group("name").strip(),
                    "seller": match.group("seller").strip(),
                    "qty": int(match.group("qty")),
                })
                
            return{
                'order_id': order_id,
                'products':products,
                'status':mail_type
            }