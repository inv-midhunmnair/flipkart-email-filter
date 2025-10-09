from django.core.management.base import BaseCommand
from core.utils.save_extracted_contents import process_flipkart_emails_batch

class Command(BaseCommand):
    help = 'Fetch and parse new Flipkart emails'

    def handle(self, *args, **kwargs):
        process_flipkart_emails_batch()
        self.stdout.write(self.style.SUCCESS('Cron executed successfully'))