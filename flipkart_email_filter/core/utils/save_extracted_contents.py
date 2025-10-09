from datetime import datetime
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
            # Fetch new emails for this user
            new_emails = fetch_flipkart_emails_for_user(user.id)
            new_emails.reverse()
            
            if not new_emails:
                continue
            
            # if user.last_mail_checked:
            #     new_emails = [
            #         email for email in new_emails 
            #         if email['date'] > user.last_mail_checked
            #     ]

            # Parse all emails
            parsed_data = parse_flipkart_emails(new_emails)

            # print(parsed_data)
            
            for order_data in parsed_data['orders']:
                # Skip if parsing failed
                from django.utils import timezone

                order_date = order_data.get('order_date')
                print("check Time",order_date)
                print("now",timezone.now())
                if order_date:
                    # Make aware if naive
                    if timezone.is_naive(order_date):
                        order_date = timezone.make_aware(order_date, timezone.get_current_timezone())

                    if user.last_mail_checked and order_date <= user.last_mail_checked:
                        continue

                if 'error' in order_data:
                    continue

                # Update existing order if already exists, otherwise create
                order_obj, created = Order.objects.update_or_create(
                    user=user,
                    order_id=order_data['order_id'],
                    defaults={
                        "status": order_data['status'],
                        "expected_delivery_date": order_data['delivery_date'],
                        "ordered_date": order_data['order_date'],
                        "total_amount": order_data.get('total_amount'),
                        "seller": order_data.get('seller'),
                    }
                )

                # Add or update products
                Product.objects.filter(order=order_obj).delete()
                for product_data in order_data['products']:
                    product_name_clean = product_data['product_name'].rstrip('.0').strip()
                    Product.objects.create(
                        order=order_obj,
                        product_name=product_name_clean,
                        price=product_data['price'],
                        quantity=product_data['quantity']
                    )

            # Update the user's last_checked timestamp
            user.last_mail_checked = timezone.now()
            user.save()

        except Exception as e:
            # Log or handle errors per user
            print(f"Error processing user {user.id}: {e}")
