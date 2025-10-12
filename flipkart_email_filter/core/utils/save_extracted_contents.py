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
                        if order_data['mail_type'] == 'order placed':
                            order_obj = Order.objects.create(
                                user=user,
                                order_id=order_data['order_id'],
                                mail_type='order_placed',
                                ordered_date=order_data['order_date'],
                                total_amount=order_data['total_amount'],
                            )
                        
                            for product_data in order_data['products']:

                                try:
                                    Product.objects.create(
                                        order=order_obj,
                                        product_name=product_data['name'],
                                            price=Decimal(product_data['price']),
                                            quantity=product_data['quantity'],
                                            seller=product_data['seller'],
                                        expected_delivery_date=product_data['expected_delivery_date'],
                                            actual_delivery_date= None,
                                            status='confirmed'
                                    )
                                except Exception as e:
                                    print(f"Error creating product {product_data['name']} for order {order_obj.order_id}: {e}")

                        else:
                            pass
                        
                    except Exception as e:
                        print(f"Error creating order {order_data['order_id']} for order : {e}")
                    
                    if order_data['mail_type'] == 'shipped':
                        try:
                            Order.objects.update_or_create(
                                user=user,
                                order_id=order_data['order_id'],
                                defaults={
                                    "mail_type":'shipped'
                                }
                            )
                            
                            for product_data in order_data['products']:
                                try:
                                    Product.objects.filter(order__order_id=order_data['order_id'],product_name=product_data['name']).update(
                                        status='shipped'
                                    )
                                    
                                except Exception as e:
                                    print(f"Error updating shipped product {product_data['name']} for order {order_obj.order_id}: {e}") 
                                    
                        except Exception as e:
                            print(f"Error updating shipped order {order_data['order_id']} : {e}") 
                            pass
                    
                    elif order_data['mail_type'] == 'delivered':
                        try:
                            Order.objects.update_or_create(
                                user=user,
                                order_id=order_data['order_id'],
                                defaults={
                                    "mail_type":'delivered'
                                }
                            )
                            
                            for product_data in order_data['products']:
                            # product_name_clean = product_data['product_name'].rstrip('.0').strip()
                                try:
                                    Product.objects.filter(order__order_id=order_data['order_id'],product_name=product_data['name']).update(
                                        actual_delivery_date=order_data['actual_delivery_date'],
                                        status='delivered'
                                    )
                                    
                                except Exception as e:
                                    print(f"Error updating delivered product {product_data['name']} for order : {e}") 
                                    
                        except Exception as e:
                            print(f"Error updating delivered order {order_data['order_id']} : {e}") 
                            pass
                    
                    elif order_data['mail_type'] == 'cancelled':
                        try:
                            Order.objects.update_or_create(
                                user=user,
                                order_id=order_data['order_id'],
                                defaults={
                                    "mail_type":'cancelled',
                                }
                            )
                            
                            for product_data in order_data['products']:
                                
                                try:
                                    Product.objects.filter(order__order_id=order_data['order_id'],product_name=product_data['name']).update(
                                        actual_delivery_date=None,
                                        status = 'cancelled',
                                        expected_delivery_date=None
                                    )
                                
                                except Exception as e:
                                    print(f"Error updating cancelled product {product_data['name']} for order {order_obj.order_id}: {e}")
                                    
                        except Exception as e:
                            print(f"Error updating cancelled order {order_data['order_id']} : {e}") 
                            pass    
                # --- Update last_mail_checked in UTC ---
                user.last_mail_checked = timezone.now()
                user.save()

        except Exception as e:
            print(f"Error processing user {user.id}: {e}")
