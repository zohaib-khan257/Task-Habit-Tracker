from django.urls import path
from .import views


urlpatterns = [
    path("",views.ListAllView.as_view(),name="list"),
    path("calendar/",views.CalendarHistoryView.as_view(),name="calendar_history"),
    path("habit/detail/<slug:slug>/",views.DetailHabitsView.as_view(),name="habits_detail"),
    path("task/detail/<slug:slug>/",views.DetailTasksView.as_view(),name="tasks_detail"),

    path("create/habit/",views.CreateHabitView.as_view(),name="create_habit"),
    path("create/task/",views.CreateTaskView.as_view(),name="create_task"),

    path("habit/update/<slug:slug>/",views.UpdateHabitsView.as_view(),name="update_habit"),
    # path("task/update/<slug:slug>/",views.UpdateTaskView.as_view(),name="update_task"),
    path("task/update/<slug:slug>/",views.EditTaskHTMXView.as_view(),name="update_task"),

    path("habit/delete/<slug:slug>/",views.DeleteHabitsView.as_view(),name="delete_habit"),
    path("task/delete/<slug:slug>/",views.DeleteTaskView.as_view(),name="delete_task"),

    path("register/",views.Register.as_view(),name="register"),
    path("login/",views.CustomLogin.as_view(),name="login"),
    path("logout/",views.CustomLogout.as_view(),name="logout"),

    path("habit/toggle/<slug:slug>/",views.ToggleHabit.as_view(),name="toggle_habit"),
    path("task/toggle/<slug:slug>/",views.ToggleTaskView.as_view(),name="toggle_task"),

    path("profile/",views.ProfileView.as_view(),name="profile"),
    path("profile/update/<slug:slug>/",views.UpdateProfile.as_view(),name="update_profile"),
]