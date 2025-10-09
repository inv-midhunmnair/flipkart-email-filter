# core/utils/extract_flipkart_mails_content.py

from bs4 import BeautifulSoup
import re
from datetime import datetime
from decimal import Decimal
from core.models import Order

import pytz


def parse_flipkart_emails(emails):
    
    parsed_orders = []
    ist = pytz.timezone('Asia/Kolkata')

    for html_content in emails:
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            text = soup.get_text(separator="\n").strip()

            # Determine order status
            status_text = "Unknown"
            if "Order Placed" in text or "Your order has been successfully placed" in text:
                status_text = "Confirmed"
            elif "Item Cancelled" in text or "has been cancelled" in text:
                status_text = "Cancelled"

            # Extract order info
            order_id = None
            order_date = None
            delivery_date = None

            if status_text == 'Confirmed':
                order_id_match = re.search(r"Order ID\s*(OD\d+)", text)
                order_id = order_id_match.group(1) if order_id_match else None

                order_date_match = re.search(r"Order placed on\s*([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})", text)
                if order_date_match:
                    order_date = datetime.strptime(order_date_match.group(1), "%b %d, %Y")

                delivery_date_match = re.search(r"Delivery\s*by\s*[\w,]*\s*(\w{3,9}\s*\d{1,2},\s*\d{4})", text)
                if delivery_date_match:
                    delivery_date = datetime.strptime(delivery_date_match.group(1), "%b %d, %Y")

            elif status_text == 'Cancelled':
                order_id_match = re.search(r"order\s+(OD\d+)", text, re.IGNORECASE)
                order_id = order_id_match.group(1) if order_id_match else None
                
                try:
                    order_obj = Order.objects.get(order_id=order_id)
                    order_date = order_obj.ordered_date
                except:
                    pass
 
            # Extract products
            products = []
            p_tags = soup.find_all("p")
            i = 0
            while i < len(p_tags):
                p_text = p_tags[i].get_text(" ", strip=True)

                # Match price
                price_match = re.search(r"₨\.?\s*([\d,]+\.?\d*)", p_text)
                if price_match:
                    price = price_match.group(1)
                    product_name = re.sub(r"₨\.?\s*[\d,]+", "", p_text).strip()

                    if not product_name or "Amount Payable" in product_name or "Item(s) total" in product_name:
                        i += 1
                        continue

                    # Extract quantity using regex from the HTML text
                    quantity = 0  # default quantity if not found
                    for j in range(1, 4):  # look at the next few p_tags
                        if i + j < len(p_tags):
                            next_text = p_tags[i + j].get_text(" ", strip=True)
                            # Regex for quantity like "Qty: 2"
                            qty_match = re.search(r"Qty\s*[:x]?\s*(\d+)", next_text, re.IGNORECASE)
                            if qty_match:
                                quantity = int(qty_match.group(1))
                                break

                    products.append({
                        "product_name": product_name,
                        "price": price,
                        "quantity": quantity
                    })
                i += 1

            # Seller
            seller_match = re.search(r"Seller:\s*([\w\d]+)", text)
            seller = seller_match.group(1) if seller_match else None

            # Total price
            total_price = None
            if status_text == 'Confirmed' and products:
                try:
                    total_price = sum([Decimal(p['price'].replace(',', '')) for p in products])
                except Exception:
                    total_price = None
            if status_text == 'Cancelled' and products:
                try:
                    total_price = sum([Decimal(p['price'].replace(',', '')) for p in products])
                except Exception:
                    total_price = None

            parsed_orders.append({
                "order_id": order_id,
                "status": status_text,
                "order_date": order_date,
                "products": products,
                "total_amount": total_price,
                "seller": seller,
                "delivery_date": delivery_date,
            })

        except Exception as e:
            parsed_orders.append({"error": str(e)})

    return {
        "parsed_count": len(parsed_orders),
        "orders": parsed_orders
    }
