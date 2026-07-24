from django.contrib import admin
from  .models import Habits,Tasks

class AdminHabit(admin.ModelAdmin):
    list_display=["name","date","priority"]
    list_filter=["name","priority"]

class AdminTask(admin.ModelAdmin):
    list_display=["name","date","priority"]   
    list_filter=['name',"priority"] 

# Register your models here.
admin.site.register(Habits,AdminHabit)
admin.site.register(Tasks,AdminTask)
