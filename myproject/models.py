from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


# Create your models here.
class Tasks(models.Model):
    STATUS_CHOICE=((1,"Low"),
                   (2,"Medium"),
                   (3,"High"))
    name=models.CharField(max_length=20)
    notes=models.TextField()
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    priority=models.IntegerField(choices=STATUS_CHOICE,default=1)
    date=models.DateField()
    end_date=models.DateField(blank=True,null=True)
    slug=models.SlugField(unique=True,blank=True)
    completed=models.BooleanField(default=False)


    class Meta:
        verbose_name_plural="Tasks"

    def __str__(self):
        return self.name
    
    def save(self,*args, **kwargs):
        self.slug=slugify(self.name)
        return super().save(*args, **kwargs)
    

    
class Habits(models.Model):
    STATUS_CHOICE=((1,"Easy"),
                   (2,"Medium"),
                   (3,"Hard"))
    name=models.CharField(max_length=20)
    notes=models.TextField()
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    priority=models.IntegerField(choices=STATUS_CHOICE,default=1)
    date=models.DateField()
    slug=models.SlugField(unique=True,blank=True)
    completed=models.BooleanField(default=False)


    def save(self, *args, **kwargs):
        self.slug=slugify(self.name)
        return super().save(*args, **kwargs)
    
    class Meta:
        verbose_name_plural="Habits"    

    def __str__(self):
        return self.name    

class Profile(models.Model):
    STATUS_CHOICES=(("light","Light"),
                    ("dark","Dark"),)
    name=models.CharField(max_length=20)
    age=models.PositiveIntegerField(default=18)
    email=models.EmailField(blank=True,null=True)
    description=models.TextField(blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    slug=models.SlugField(unique=True,blank=True)
    dark_mode=models.TextField(max_length=10,choices=STATUS_CHOICES,default="light")

    def save(self, *args, **kwargs):
        self.slug=slugify(self.name)
        return super().save(*args, **kwargs)
    

class Streak(models.Model):
    habit=models.OneToOneField(Habits,on_delete=models.CASCADE,related_name="streak",null=True,blank=True)
    streak_count=models.PositiveIntegerField(default=0)
    last_streak=models.DateField(blank=True,null=True)  
    










