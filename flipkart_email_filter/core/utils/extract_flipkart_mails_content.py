from bs4 import BeautifulSoup
import re
from datetime import datetime,date
from decimal import Decimal

def parse_flipkart_emails(emails):
    """
    Parse multiple Flipkart emails (HTML) and extract structured order details.

    Args:
        emails (list): List of emails, each as a dict with 'body' and 'sent_time'

    Returns:
        dict: Parsed orders with count
    """
    parsed_orders = []

    if len(emails)>0:
        for html_content in emails:
            try:
                soup = BeautifulSoup(html_content, "html.parser")
                text = soup.get_text(separator="\n").strip()

            # --- Determine order status ---
            mail_type = None
            if 'Your order has been successfully placed' in text:
                mail_type = 'order placed'
            elif 'has been cancelled by the seller' in text:
                mail_type = 'cancelled'
            elif 'your order have been shipped' in text or 'Items have been shipped' in text:
                mail_type = 'shipped'
            elif 'your order has been' in text and 'delivered' in text:
                mail_type = 'delivered'

            # --- Parse based on status ---
            if mail_type == 'order placed':
                # Order ID
                order_id_match = re.search(r"Order ID\s*(OD\d{15,18})", text)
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
                    
                    order_obj = Order.objects.get(order_id=order_id)
                    order_date = order_obj.ordered_date

                # Extract products
                products = []
                p_tags = soup.find_all("p")
                i = 0
                while i < len(p_tags):
                    p_text = p_tags[i].get_text(" ", strip=True)
                    price_match = re.search(r"₨\.?\s*([\d,]+\.?\d*)", p_text)

                    if price_match:
                        price = price_match.group(1)
                        product_name = re.sub(r"₨\.?\s*[\d,]+", "", p_text).strip()

                        if not product_name or "Amount Payable" in product_name or "Item(s) total" in product_name:
                            i += 1
                            continue

                        quantity = 1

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
