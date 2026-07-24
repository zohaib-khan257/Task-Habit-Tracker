from django import forms 
from .models import Habits,Tasks,Profile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class HabitsForm(forms.ModelForm):
    class Meta:
        model=Habits
        fields=["name","notes","priority","date"]
        widgets={"date":forms.DateTimeInput(attrs={'type':'date'})}

class TasksForm(forms.ModelForm):
    class Meta:
        model=Tasks
        fields=["name","notes","priority","date","end_date"] 
        widgets={"date":forms.DateTimeInput(attrs={'type':'date'}),"end_date":forms.DateTimeInput(attrs={"type":"date"})}    
        

class CustomForm(UserCreationForm):
    class Meta:
        model=User
        fields=["username","email","password1","password2"]

class ProfileForm(forms.ModelForm):
    class Meta:
        model=Profile
        fields=["name","age","description","dark_mode","email"]        