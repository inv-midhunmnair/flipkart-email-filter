from bs4 import BeautifulSoup
import re
from datetime import datetime

def parse_flipkart_emails(emails):
    """
    Parse Flipkart order emails and extract structured order details.

    Args:
        emails (list): List of raw HTML email strings.

    Returns:
        dict: Parsed order data with count and list of orders.
    """
    if not emails:
        return {"parsed_count": 0, "orders": []}

    parsed_orders = []

    for html_content in emails:
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            text = soup.get_text(separator="\n").strip()

            # --- Determine order status ---
            status_text = "Unknown"
            if "Order Placed" in text or "Your order has been successfully placed" in text:
                status_text = "Confirmed"
            elif "Item Cancelled" in text or "has been cancelled" in text:
                status_text = "Cancelled"

            # --- Extract order info ---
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

            # --- Extract products with price and quantity ---
            products = []
            p_tags = soup.find_all("p")
            i = 0
            while i < len(p_tags):
                p_text = p_tags[i].get_text(" ", strip=True)
                price_match = re.search(r"₨\.?\s*([\d,]+\.?\d*)", p_text)

                if price_match:
                    price = price_match.group(1)
                    product_name = re.sub(r"₨\.?\s*[\d,]+", "", p_text).strip()

                    # Skip non-product lines
                    if not product_name or "Amount Payable" in product_name or "Item(s) total" in product_name:
                        i += 1
                        continue

                    # Default quantity
                    quantity = 1

                    # Check next 2 <p> tags for Qty
                    for j in range(1, 3):
                        if i + j < len(p_tags):
                            next_text = p_tags[i + j].get_text(" ", strip=True)
                            qty_match = re.search(r"Qty:\s*(\d+)", next_text)
                            if qty_match:
                                quantity = int(qty_match.group(1))
                                break

                    products.append({
                        "product_name": product_name,
                        "price": price.strip(),
                        "quantity": quantity
                    })
                i += 1

            # --- Extract seller ---
            seller_match = re.search(r"Seller:\s*([\w\d]+)", text)
            seller = seller_match.group(1) if seller_match else None

            # --- Extract total order price ---
            total_price = None
            if status_text == 'Confirmed':
                total_match = re.search(r"Amount Payable\s*₨\.?\s*([\d,]+\.?\d*)", text)
                total_price = total_match.group(1) if total_match else None
            if status_text == 'Cancelled':
                total_price = price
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
