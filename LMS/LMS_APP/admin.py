from django.contrib import admin
from .models import*


#TabularInline of what_you_learn
class What_you_learn_TabularInline(admin.TabularInline):
    model=What_you_learn


#TabularInline of Requirements
class Requirements_TabularInline(admin.TabularInline):
    model=Requirements

#TabularInline of video
class Video_TabularInline(admin.TabularInline):
    model=Video


class Couurse_Admin(admin.ModelAdmin):
    inlines=(What_you_learn_TabularInline,Requirements_TabularInline,Video_TabularInline)





# Register your models here.
#categories
admin.site.register(Categories)

#Course
admin.site.register(Course,Couurse_Admin)

#Author
admin.site.register(Author)

#level 
admin.site.register(Level)

#what_you_learn
admin.site.register(What_you_learn)


#Requirements
admin.site.register(Requirements)

#lesson
admin.site.register(Lesson)

#Video 
admin.site.register(Video)

#language
admin.site.register(Language)


#UserCourse
admin.site.register(UserCourse)


#payment
admin.site.register(Payment)





