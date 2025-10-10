from decimal import Decimal
from django.utils import timezone
from core.models import User, Order, Product
from .fetch_flipkart_mails import fetch_flipkart_emails_for_user
from .extract_flipkart_mails_content import parse_flipkart_emails


def process_flipkart_emails_batch():
    """
    Fetch, parse, and store Flipkart orders for all Google-authenticated users.
    To be called from a cronjob.
    """
    users = User.objects.filter(is_google_authenticated=True)

    for user in users:
        try:
            # Fetch new emails
            new_emails = fetch_flipkart_emails_for_user(user.id)
            new_emails.reverse()
            
            if len(new_emails)>0:
                
                parsed_data = parse_flipkart_emails(new_emails)
                print(parsed_data)
                for order_data in parsed_data["orders"]:
                    try:
                        if order_data['status'] == 'Confirmed':
                            order_obj, created = Order.objects.update_or_create(
                                user=user,
                                order_id=order_data['order_id'],
                                defaults={
                                    "status": order_data['status'],
                                    "expected_delivery_date": order_data['delivery_date'],
                                    "ordered_date": order_data['order_date'],
                                    "total_amount": order_data['total_amount'],
                                    "seller": order_data['seller'],
                                }
                            )
                        
                    except Exception as e:
                        print(f"Error saving order {order_data['order_id']} for user {user.id}: {e}")
                        continue

                    # --- Add or update products only for confirmed orders ---
                    if order_data['status'] == "Confirmed":
                        for product_data in order_data['products']:
                            product_name_clean = product_data['product_name'].rstrip('.0').strip()

                            try:
                                Product.objects.update_or_create(
                                    order=order_obj,
                                    product_name=product_name_clean,
                                    defaults={
                                        "price": Decimal(product_data['price']),
                                        "quantity": product_data['quantity']
                                    }
                                )
                            except Exception as e:
                                print(f"Error saving product {product_name_clean} for order {order_obj.order_id}: {e}")
                    else:
                        pass
                    
                    if order_data['status'] == 'Shipped':
                        try:
                            Order.objects.update_or_create(
                                user=user,
                                order_id=order_data['order_id'],
                                defaults={
                                    "status":order_data['status']
                                }
                            )
                        except Exception as e:
                            pass
                    
                    elif order_data['status'] == 'Delivered':
                        try:
                            Order.objects.update_or_create(
                                user=user,
                                order_id=order_data['order_id'],
                                defaults={
                                    "status":order_data['status'],
                                    "actual_delivery_date":order_data['actual_delivery_date']
                                }
                            )
                        except Exception as e:
                            pass
                    
                    elif order_data['status'] == 'Cancelled':
                        try:
                            Order.objects.update_or_create(
                                user=user,
                                order_id=order_data['order_id'],
                                defaults={
                                    "status":order_data['status'],
                                    'expected_delivery_date':None
                                }
                            )
                        except Exception as e:
                            pass    
                # --- Update last_mail_checked in UTC ---
                user.last_mail_checked = timezone.now()
                user.save()

        except Exception as e:
            print(f"Error processing user {user.id}: {e}")
