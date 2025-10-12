from bs4 import BeautifulSoup
import re
from datetime import datetime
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

    for email_data in emails:
        try:
            sent_time = email_data.get('sent_time')
            html_content = email_data.get('body')
            if not html_content:
                continue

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

                # Order date
                order_date_match = re.search(r"Order placed on\s*(\w{3,9}\s\d{1,2},\s\d{4})", text)
                order_date = datetime.strptime(order_date_match.group(1), "%b %d, %Y").date() if order_date_match else None

                # # Delivery date
                # delivery_date_match = re.search(r"Delivery\s*by\s*(\w{3,9},\s\w{3,9}\s\d{1,2},\s\d{4})", text)
                # delivery_date = datetime.strptime(delivery_date_match.group(1), "%a, %b %d, %Y") if delivery_date_match else None

                # Total payable
                total_payable_match = re.search(
                r"(?:Amount Payable(?: on Delivery)?|Amount Paid)\s*₨\.\s*([\d,.]+)",
                text
                 )

                total_payable = float(total_payable_match.group(1).replace(',', '')) if total_payable_match else None

                # Products
                product_regex = re.compile(
                    r"(?P<name>.+?)\n₨\.\s*(?P<price>[\d,.]+)"
                    r"(?:\nDelivery\nby\s*(?P<delivery>.+?))?"
                    r"\nSeller:\s*(?P<seller>.+?)\nQty:\s*(?P<qty>\d+)",
                    re.IGNORECASE
                )

                products = []
                for match in product_regex.finditer(text):
                    products.append({
                        "name": match.group("name").strip(),
                        "price": Decimal(match.group("price").replace(',', '')),
                        "expected_delivery_date": datetime.strptime(match.group("delivery"),"%a, %b %d, %Y").date(),
                        "seller": match.group("seller").strip(),
                        "quantity": int(match.group("qty")),
                        "status":"confirmed"
                    })

                parsed_orders.append({
                    "order_id": order_id,
                    "mail_type": mail_type,
                    "order_date": order_date,
                    "total_amount": total_payable,
                    "products": products
                })

            elif mail_type == 'cancelled':
                order_id_match = re.search(r"your order\s*(OD\d{15,18})", text, re.IGNORECASE)
                order_id = order_id_match.group(1) if order_id_match else None

                product_regex = re.compile(
                r"(?P<name>.+?)\n₨\.\s*(?P<price>[\d,.]+)"
                r"(?:\nDelivery\nby\s*(?P<delivery>.+?))?"
                r"\nSeller:\s*(?P<seller>.+?)\nQty:\s*(?P<qty>\d+)",
                re.IGNORECASE
              )

                products = []
                for match in product_regex.finditer(text):
                    products.append({
                        "name": match.group("name").strip(),
                        "price": float(match.group("price").replace(',', '')),
                        "seller": match.group("seller").strip(),
                        "quantity": int(match.group("qty")),
                        "status":"cancelled"
                    })
                
                parsed_orders.append({
                    "order_id": order_id,
                    "mail_type": mail_type,
                    'products':products
                })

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
                        "name": m.group("name").strip(),
                        "seller": m.group("seller").strip(),
                        "quantity": int(m.group("qty")),
                        "price": int(m.group("price")),
                    })
                
                parsed_orders.append({
                    "order_id": order_id,
                    "mail_type": mail_type,
                    'products':products
                })

            elif mail_type == 'delivered':
                order_id_match = re.search(r"Order ID\s*(OD\d{15,18})", text, re.IGNORECASE)
                order_id = order_id_match.group(1) if order_id_match else None

                product_regex = re.compile(
                r"(?P<name>[A-Za-z0-9 ,\-&'()\/]+)\nSeller:\s*(?P<seller>.+?)\nQty:\s*(?P<qty>\d+)",
                re.IGNORECASE
            )
                sent_time = datetime.fromisoformat(sent_time.replace("Z", "+00:00")).date()

                products = []
                for match in product_regex.finditer(text):
                    products.append({
                        "name": match.group("name").strip(),
                        "seller": match.group("seller").strip(),
                        "quantity": int(match.group("qty")),
                    })
                    parsed_orders.append({
                        "order_id": order_id,
                        "mail_type": mail_type,
                        "actual_delivery_date": sent_time,
                        "products":products
                    })

        except Exception as e:
            parsed_orders.append({"error": str(e)})

    return {
        "parsed_count": len(parsed_orders),
        "orders": parsed_orders
    }
