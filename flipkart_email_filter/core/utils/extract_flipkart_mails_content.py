# core/utils/extract_flipkart_mails_content.py

from bs4 import BeautifulSoup
import re
from datetime import datetime,date
from decimal import Decimal
from core.models import Order

def parse_flipkart_emails(emails):
    
    parsed_orders = []

    if len(emails)>0:
        print(emails)
        for email_data in emails:
            try:
                sent_time = email_data['sent_time']
                html_content = email_data['body']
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
                    
                    # Extract products
                    products = []
                    p_tags = soup.find_all("p")

                    for p_tag in p_tags:
                        p_text = p_tag.get_text(" ", strip=True)

                        # Extract price
                        price_match = re.search(r"₨\.?\s*([\d,]+\.?\d*)", p_text)
                        if not price_match:
                            continue
                        price = price_match.group(1)

                        # Extract quantity, default to 1 if not found
                        quantity_match = re.search(r"Qty:\s*(\d+)", p_text)
                        quantity = int(quantity_match.group(1)) if quantity_match else 0

                        # Extract product name by removing price and quantity info
                        product_name = re.sub(r"(₨\.?\s*[\d,]+|Qty:\s*\d+)", "", p_text).strip()

                        # Skip non-product lines
                        if not product_name or any(skip in product_name for skip in ["Amount Payable", "Item(s) total"]):
                            continue

                        products.append({
                            "product_name": product_name,
                            "price": price,
                            "quantity": quantity
                        })



                    # Seller
                    seller_match = re.search(r"Seller:\s*([\w\d]+)", text)
                    seller = seller_match.group(1) if seller_match else None
                    
                    # Total price
                    amount_match = re.search(r"₨\.?\s*([\d,]+\.?\d*)", text)
                    total_price = Decimal(amount_match.group(1).replace(",", ""))

                    parsed_orders.append({
                        "order_id": order_id,
                        "status": status_text,
                        "order_date": order_date,
                        "products": products,
                        "total_amount": total_price,
                        "seller": seller,
                        "delivery_date": delivery_date,
                    })

                elif status_text == 'Cancelled':
                    order_id = re.findall(r'OD\d{18}', text)
                    order_id = order_id[0]
                                        
                    parsed_orders.append({
                    "order_id": order_id,
                    "status": status_text,
                    "expected_delivery_date": None,
                })
                
                elif status_text == 'Shipped':
                    order_id_match = re.search(r"order\s+(OD\d+)", text, re.IGNORECASE)
                    order_id = order_id_match.group(1) if order_id_match else None
                    
                    parsed_orders.append({
                    "order_id": order_id,
                    "status": status_text
                })
                
                elif status_text == 'Delivered':
                    order_id_match = re.search(r"order\s+(OD\d+)", text, re.IGNORECASE)
                    order_id = order_id_match.group(1) if order_id_match else None
                    
                    actual_delivery_date = sent_time
                    
                    parsed_orders.append({
                    "order_id": order_id,
                    "status": status_text,
                    "actual_delivery_date":actual_delivery_date
                })   
                
            except Exception as e:
                parsed_orders.append({"error": str(e)})

        return {
            "parsed_count": len(parsed_orders),
            "orders": parsed_orders
        }
