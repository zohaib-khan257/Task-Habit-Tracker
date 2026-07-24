from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse_lazy
from django.views import View
from .models import Habits,Tasks,Profile,Streak
from .forms import HabitsForm,TasksForm,CustomForm,ProfileForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView,LogoutView
from datetime import date,timedelta,timezone
from django.db.models.functions import ExtractIsoWeekDay
from django.db.models import Count, Q
from django.http import HttpResponse
import json
import calendar
from collections import defaultdict


# Create your views here.
class CalendarHistoryView(LoginRequiredMixin, View):
    def get(self, request):
        selected_month = int(request.GET.get("month", date.today().month))
        selected_year = int(request.GET.get("year", date.today().year))

        month_start = date(selected_year, selected_month, 1)
        month_end = date(selected_year, selected_month, calendar.monthrange(selected_year, selected_month)[1])

        if selected_month == 12:
            prev_month = date(selected_year, selected_month - 1, 1)
            next_month = date(selected_year + 1, 1, 1)
        elif selected_month == 1:
            prev_month = date(selected_year - 1, 12, 1)
            next_month = date(selected_year, selected_month + 1, 1)
        else:
            prev_month = date(selected_year, selected_month - 1, 1)
            next_month = date(selected_year, selected_month + 1, 1)

        history_map = defaultdict(list)

        habits = Habits.objects.filter(user=request.user, date__range=[month_start, month_end]).order_by("date", "priority")
        for habit in habits:
            history_map[habit.date].append({
                "type": "habit",
                "name": habit.name,
                "slug": habit.slug,
                "completed": habit.completed,
                "priority": habit.priority,
            })

        tasks = Tasks.objects.filter(
            user=request.user,
            date__lte=month_end,
        ).filter(Q(end_date__gte=month_start) | Q(end_date__isnull=True)).order_by("date", "priority")
        for task in tasks:
            task_start = max(task.date, month_start)
            task_end = min(task.end_date or task.date, month_end)
            current_day = task_start

            while current_day <= task_end:
                history_map[current_day].append({
                    "type": "task",
                    "name": task.name,
                    "slug": task.slug,
                    "completed": task.completed,
                    "priority": task.priority,
                })
                current_day += timedelta(days=1)

        calendar_grid = []
        month_calendar = calendar.Calendar(firstweekday=0)

        for week in month_calendar.monthdatescalendar(selected_year, selected_month):
            week_data = []
            for day in week:
                week_data.append({
                    "date": day,
                    "is_current_month": day.month == selected_month,
                    "items": history_map.get(day, []),
                })
            calendar_grid.append(week_data)

        return render(request, "myproject/calendar_history.html", {
            "calendar_grid": calendar_grid,
            "selected_month": month_start,
            "month_name": month_start.strftime("%B %Y"),
            "prev_month": prev_month,
            "next_month": next_month,
        })


class ListAllView(View):
    def get(self,request):
    
        if request.user.is_authenticated:
            today_habits=Habits.objects.filter(user=request.user).order_by("-priority")
            today=(Habits.objects.filter(user=request.user).values("date").annotate(total=Count("id")).order_by("date"))

            week_start = date.today() - timedelta(days=date.today().weekday())
            week_end = week_start + timedelta(days=6)

            week=(Habits.objects.filter(user=request.user, date__range=[week_start, week_end])
                .annotate(weekly=ExtractIsoWeekDay("date"))
                .values("weekly")
                .annotate(total=Count("id"))
                .order_by("weekly"))

            days = {
                1: "Monday",
                2: "Tuesday",
                3: "Wednesday",
                4: "Thursday",
                5: "Friday",
                6: "Saturday",
                7: "Sunday",
            }
            week = list(week)

            for item in week:
                item["day_name"] = days[item["weekly"]]


            for habit in today_habits:
                streak=habit.streak
                if habit.completed:
                    if habit.streak.last_streak!=date.today():
                        habit.completed=False
                        habit.save()    

                if streak.last_streak and streak.last_streak < date.today() - timedelta(days=1):
                        streak.streak_count = 0
                        streak.save()    

            due_habits=Habits.objects.filter(user=request.user,date__lt=date.today(),completed=False).order_by("-priority")   
            upcomming_habits=Habits.objects.filter(user=request.user,date__gt=date.today()).order_by("-priority")        

            today_tasks=Tasks.objects.filter(user=request.user,date__lte=date.today(),end_date__gte=date.today()).order_by("-priority")
            upcomming_tasks=Tasks.objects.filter(user=request.user,date__gt=date.today()).order_by("-priority")
            due_tasks=Tasks.objects.filter(user=request.user,date__lt=date.today(),completed=False).order_by("-priority")

            task_completed = Tasks.objects.filter(user=request.user, completed=True).count()
            task_pending = Tasks.objects.filter(user=request.user, completed=False).count()
        else:
            today_habits=Habits.objects.none()
            due_habits=Habits.objects. none()
            upcomming_habits=Habits.objects.none()    

            today_tasks=Tasks.objects.none()
            upcomming_tasks=Tasks.objects.none()
            due_tasks=Tasks.objects.none()
            today=[]
            week=[]
            task_completed = 0
            task_pending = 0

        daily_labels = [str(item["date"]) for item in today]
        daily_data = [item["total"] for item in today]

        weekly_labels = [item["day_name"] for item in week]
        weekly_data = [item["total"] for item in week]

        return render(request,"myproject/list.html",{
            'today_habits':today_habits,
            'due_habits':due_habits,
            'upcomming_habits':upcomming_habits,
            'today_tasks':today_tasks,
            'upcomming_tasks':upcomming_tasks,
            'due_tasks':due_tasks,
            'today':today,
            'week':week,
            "daily_labels": json.dumps(daily_labels),
            "daily_data": json.dumps(daily_data),
            "weekly_labels": json.dumps(weekly_labels),
            "weekly_data": json.dumps(weekly_data),
            "task_chart_data": json.dumps([task_completed, task_pending]),
        })



class DetailHabitsView(View):
    def get(self,request,slug):
        habits=get_object_or_404(Habits,slug=slug,user=request.user)
        return render(request,"myproject/Detail_habits.html",{
            'habits':habits,
        })    

class DetailTasksView(View):
    def get(self,request,slug):
        tasks=get_object_or_404(Tasks,slug=slug,user=request.user)
        return render(request,"myproject/Detail_tasks.html",{
            'tasks':tasks,
        })        


class CreateTaskView(LoginRequiredMixin,View):
    def get(self,request):
        tasks=TasksForm()
        return render(request,"myproject/create_task.html",{
            'tasks':tasks,
        })  
    
    def post(self,request):
        form=TasksForm(request.POST)
        if form.is_valid():
            task=form.save(commit=False)
            task.user=request.user
            task.save()

        return redirect("list")    


    
class CreateHabitView(LoginRequiredMixin,View):
    def get(self,request):
        habits=HabitsForm()
        return render(request,"myproject/create_habits.html",{
            'habits':habits,
        })    
    
    def post(self,request):
        form=HabitsForm(request.POST)
        if form.is_valid():
            habit=form.save(commit=False)
            habit.user=request.user
            habit.save()
            Streak.objects.create(habit=habit)
            return redirect("list")
        
        return render(request,"myproject/create_habits.html",{
            'habits':form,
        })    
            
    
class UpdateHabitsView(LoginRequiredMixin,View):
    def get(self,request,slug):
        habit=get_object_or_404(Habits,slug=slug,user=request.user)
        form=HabitsForm(instance=habit)
        return render(request,"myproject/update_habit.html",{
            "form":form,
            "habit":habit
        })
    
    def post(self,request,slug):
        habit=get_object_or_404(Habits,slug=slug,user=request.user)
        form=HabitsForm(request.POST,instance=habit)

        if form.is_valid():
            habit.save()  
        
        return render(request,"myproject/habit.html",{
            "form":form,
            "habit":habit,
        })    



class EditTaskHTMXView(LoginRequiredMixin, View):
    def get(self, request, slug):
        task = get_object_or_404(Tasks,slug=slug,user=request.user)
        form = TasksForm(instance=task)
        return render(request,"myproject/update_task.html",{
                "task": task,
                "form": form,
            })

    def post(self, request, slug):
        task = get_object_or_404(Tasks,slug=slug,user=request.user)
        form = TasksForm(request.POST,instance=task)

        if form.is_valid():
            form.save()

        return render(request,"myproject/task.html",{
                "task": task,
            })

    
class DeleteHabitsView(LoginRequiredMixin, View):
    def delete(self, request, slug):
        habit = get_object_or_404(Habits,slug=slug,user=request.user)
        habit.delete()

        return HttpResponse("")

class DeleteTaskView(LoginRequiredMixin,View):
    def delete(self,request,slug):
        task=get_object_or_404(Tasks,slug=slug,user=request.user)
        task.delete()

        return HttpResponse("")
    
class Register(View):
    def get(self,request):
        form=CustomForm()
        return render(request,"myproject/register.html",{
            "form":form
        })
    
    def post(self,request):
        form=CustomForm(request.POST)
        if form.is_valid():
            user=form.save()
            Profile.objects.create(user=user,name=user.username)
            return redirect("login")

        return render(request,"myproject/register.html",{
            "form":form,
        })     

class CustomLogin(LoginView):
    template_name="myproject/login.html"

class CustomLogout(LogoutView):
    next_page="list"    

class ToggleHabit(View):
    def post(self,request,slug):
        habit=get_object_or_404(Habits,slug=slug,user=request.user)
        habit.completed=not habit.completed
        streak=habit.streak
        
        if habit.completed:
            today=date.today()
            if streak.last_streak==today:
                pass
            elif streak.last_streak is None:
                streak.streak_count=1
            elif streak.last_streak==today-timedelta(days=1):
                streak.streak_count+=1
            else:
                streak.streak_count=1
            streak.last_streak=today
            streak.save()
        habit.save()             

        return render(request,"myproject/habit.html",{
            "habit": habit,
            "today": True,
            })
    
class ToggleTaskView(View):
    def post(self,request,slug):
        task=get_object_or_404(Tasks,slug=slug,user=request.user)
        task.completed=not task.completed
        task.save()

        return render(request,"myproject/task.html",{
            "task": task,
            "today": True,
            })
    
class ProfileView(LoginRequiredMixin, View):
    def get(self,request):
        profile=get_object_or_404(Profile,user=request.user)
        return render(request,"myproject/profile.html",{
            'profile':profile,
        })

class UpdateProfile(LoginRequiredMixin, View):
    def get(self,request,slug):
        profile=get_object_or_404(Profile,slug=slug,user=request.user)
        form=ProfileForm(instance=profile)
        return render(request,"myproject/update_profile.html",{
            'form':form,
            'profile':profile,
        })
    
    def post(self,request,slug):
        profile=get_object_or_404(Profile,slug=slug,user=request.user)
        form=ProfileForm(request.POST,instance=profile)

        if form.is_valid():
            form.save()
            return redirect("profile")

        return render(request,"myproject/update_profile.html",{
            'form':form,
            'profile':profile,
        })















