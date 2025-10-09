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































































































































































































































































# from google.oauth2.credentials import Credentials
# from googleapiclient.discovery import build
# import base64
# from email.utils import parsedate_to_datetime
# from datetime import timezone

# class FetchFlipkartEmailsView(APIView):
#     """
#     Fetch Flipkart emails for an authenticated user
#     """
#     def get(self, request, id):
#         try:
#             user = User.objects.get(id=id)

#             if not user.is_google_authenticated:
#                 return Response({"error": "User not Google authenticated"}, status=status.HTTP_403_FORBIDDEN)

#             # Build Gmail API credentials
#             creds = Credentials(
#                 token=user.google_access_token,
#                 refresh_token=user.google_refresh_token,
#                 token_uri="https://oauth2.googleapis.com/token",
#                 client_id=config('GOOGLE_CLIENT_ID'),
#                 client_secret=config('GOOGLE_CLIENT_SECRET')
#             )

#             flipkart_senders = [
#                 "noreply@ncb.flipkart.com",
#                 "noreply@nct.flipkart.com",
#                 "no-reply@nct.flipkart.com",
#                 "no-reply@ncb.flipkart.com"
#                 ]
            
#             # --- Fetch Flipkart emails ---
#             service = build("gmail", "v1", credentials=creds)
#             query = "from:(" + " OR ".join(flipkart_senders) + ")"
#             results = service.users().messages().list(userId='me', q=query, maxResults=10).execute()
#             messages = results.get('messages', [])

#             email_bodies = []

#             for msg in messages:
#                 msg_data = service.users().messages().get(userId='me', id=msg['id'],format='full').execute()
#                 payload = msg_data.get('payload', {})
#                 parts = payload.get('parts', [])
#                 body_data = None
#                 headers=payload['headers']
#                 date_header = next((h['value'] for h in headers if h['name'].lower() == 'date'), None)

#                 try:
#                     msg_datetime = parsedate_to_datetime(date_header)
#                 except Exception:
#                     continue

#                 latest_timestamp = user.last_mail_checked
#                 if latest_timestamp is None:
#                     latest_timestamp = datetime(1970, 1, 1, tzinfo=timezone.utc)
                    
#                 # if msg_datetime <= latest_timestamp:
#                 #     continue
#                 print(msg_datetime,"Message Time")
#                 for part in parts:
#                     if part.get('mimeType') == 'text/html':
#                         body_data = part['body'].get('data')
#                         break
                
#                 if body_data:
#                     decoded_body = base64.urlsafe_b64decode(body_data).decode('utf-8')
#                     email_bodies.append(decoded_body)

#             return Response({
#                 "message_count": len(email_bodies),
#                 "emails": email_bodies
#             })

#         except User.DoesNotExist:
#             return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
#         except Exception as e:
#             return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# from rest_framework.views import APIView
# from rest_framework.response import Response
# from datetime import datetime
# from bs4 import BeautifulSoup
# import re
# from core.models import Order

# class ParseFlipkartEmailsView(APIView):
#     """
#     View to parse Flipkart order emails and extract structured order details.
#     Accepts POST with 'emails' list containing raw HTML emails.
#     """

#     def post(self, request):
#         emails = request.data.get("emails", [])
#         if not emails:
#             return Response({"error": "No emails provided"}, status=400)

#         parsed_orders = []

#         for html_content in emails:
#             try:
#                 soup = BeautifulSoup(html_content, "html.parser")

#                 # --- Determine order status ---
#                 text = soup.get_text(separator="\n").strip()
#                 status_text = "Unknown"
#                 if "Order Placed" in text or "Your order has been successfully placed" in text:
#                     status_text = "Confirmed"
#                 elif "Item Cancelled" in text or "has been cancelled" in text:
#                     status_text = "Cancelled"

#                 # --- Extract order info ---
#                 order_id = None
#                 order_date = None
#                 delivery_date = None

#                 if status_text == 'Confirmed':
#                     order_id_match = re.search(r"Order ID\s*(OD\d+)", text)
#                     order_id = order_id_match.group(1) if order_id_match else None

#                     order_date_match = re.search(r"Order placed on\s*([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})", text)
#                     if order_date_match:
#                         order_date = datetime.strptime(order_date_match.group(1), "%b %d, %Y")

#                     delivery_date_match = re.search(r"Delivery\s*by\s*[\w,]*\s*(\w{3,9}\s*\d{1,2},\s*\d{4})", text)
#                     if delivery_date_match:
#                         delivery_date = datetime.strptime(delivery_date_match.group(1), "%b %d, %Y")

#                 elif status_text == 'Cancelled':
#                     order_id_match = re.search(r"order\s+(OD\d+)", text, re.IGNORECASE)
#                     order_id = order_id_match.group(1) if order_id_match else None

#                     order_date = Order.objects.get(order_id=order_id).ordered_date
#                     total_price = Order.objects.get(order_id=order_id).total_amount
                    
#                 # --- Extract products with price and quantity ---
#                 products = []
#                 p_tags = soup.find_all("p")
#                 i = 0
#                 while i < len(p_tags):
#                     p_text = p_tags[i].get_text(" ", strip=True)
#                     price_match = re.search(r"₨\.?\s*([\d,]+\.?\d*)", p_text)
#                     if price_match:
#                         price = price_match.group(1)
#                         product_name = re.sub(r"₨\.?\s*[\d,]+", "", p_text).strip()

#                         # Skip non-product lines
#                         if not product_name or "Amount Payable" in product_name or "Item(s) total" in product_name:
#                             i += 1
#                             continue
                        
#                         # Check next 2 <p> tags for Qty
#                         for j in range(1, 3):
#                             if i + j < len(p_tags):
#                                 next_text = p_tags[i + j].get_text(" ", strip=True)
#                                 qty_match = re.search(r"Qty:\s*(\d+)", next_text)
#                                 if qty_match:
#                                     quantity = int(qty_match.group(1))
#                                     break

#                         products.append({
#                             "product_name": product_name,
#                             "price": price.strip(),
#                             "quantity": quantity
#                         })
#                     i += 1

#                 # --- Extract seller ---
#                 seller_match = re.search(r"Seller:\s*([\w\d]+)", text)
#                 seller = seller_match.group(1) if seller_match else None

#                 # --- Extract total order price ---
#                 total_price = None
#                 if status_text == 'Confirmed':
#                     total_match = re.search(r"Amount Payable\s*₨\.?\s*([\d,]+\.?\d*)", text)
#                     total_price = total_match.group(1) if total_match else None

#                 parsed_orders.append({
#                     "order_id": order_id,
#                     "status": status_text,
#                     "order_date": order_date,
#                     "products": products,
#                     "total_amount": total_price,
#                     "seller": seller,
#                     "delivery_date": delivery_date,
#                 })

#             except Exception as e:
#                 parsed_orders.append({"error": str(e)})

#         return Response({
#             "parsed_count": len(parsed_orders),
#             "orders": parsed_orders
#         }, status=200)
