from celery import shared_task
from django.core.mail import send_mail
from datetime import date,timedelta
from django.contrib.auth.models import User
from .models import Habits,Tasks
from django.conf import settings

@shared_task
def send_weekly_digest():

    start_week=date.today() - timedelta(days=date.today().weekday())
    end_week=start_week + timedelta(days=6)
    users=User.objects.all()
    for user in users:
        weekly_habit=Habits.objects.filter(user=user,date__range=(start_week,end_week))
        completed_habits=weekly_habit.filter(completed=True).count()
        pending_habits=weekly_habit.filter(completed=False).count()

        weekly_task=Tasks.objects.filter(user=user,date__lte=start_week,end_date__gte=end_week)
        pending_task=weekly_task.filter(completed=False).count()
        completed_tasks=weekly_task.filter(completed=True).count()

        send_mail(
            subject="Weekly Report",
            message = f"""
            Weekly Report

            Habits
            Completed: {completed_habits}
            Pending: {pending_habits}

            Tasks
            Completed: {completed_tasks}
            Pending: {pending_task}

            Keep building your streaks and stay productive!

            Regards,
            Task & Habit Tracker
            """,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
            fail_silently=False,
        )
    return "email sent succefully"