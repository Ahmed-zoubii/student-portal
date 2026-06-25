from celery import shared_task


@shared_task
def send_confirmation_email():
    print("confirmation email sent")