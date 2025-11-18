"""
URL configuration for LMS project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from .import views,user_login
from django.conf import settings
from django.conf.urls.static import static






urlpatterns = [
    path('admin/', admin.site.urls),

    path('base/',views.BASE,name='base'), #views.BASE is function name in views.py file

    path('',views.HOME,name="home"), #this is home page(index page)

    path('courses/',views.SINGLE_COURSE,name='single_course'), #this is single coures page

    path('course/<slug:slug>',views.COURSE_DETAILS,name='course_details'),#this is course details page  

    path('courses/filter-data/',views.FILTER_DATA,name="filter-data"), #this is product filter data

    path('contact/',views.CONTACT,name="contact"),#this is contact-us page

    path('about/',views.ABOUT,name="about"),#this is about-us page

    path('accounts/register/',user_login.REGISTER,name="register"),#this is account-register page

    path('accounts/',include('django.contrib.auth.urls')),# this is login account 

    path('dologin/',user_login.DOLOGIN,name='dologin'),#this is do login 

    #path('accounts/',include('django.contrib.auth.urls')), #this is forgot password

    path('logout/',user_login.LOGOUT,name="logout"), #this is logout

    path('accounts/profile/',user_login.PROFILE,name="profile"),#this is profile page

    path('accounts/profile_update/',user_login.PROFILE_UPDATE,name="profile_update"),#this is profile update page

    path('search/',views.SEARCH_COURSE,name="search_course"),#this is search page

    path('search_mycourse/',views.SEARCH_MYCOURSE,name="search_mycourse"),#this is search page

    path('404/',views.PAGE_NOT_FOUND,name='404'),#this is error page

    path('checkout/<slug:slug>',views.CHECKOUT,name="checkout"),#this is checkout page

    path('my_course/',views.MY_COURSE,name="my_course"),#this is my_course page

    path('verify_payment',views.VERIFY_PAYMENT,name="verify_payment"),#this is verify_payment page

    path('course/watch-course/<slug:slug>',views.WATCH_COURSE,name="watch_course"),#this is watch course page
 
    path('privacy_policy/',views.PRIVACY_POLICY,name="privacy_policy"),#this is privacy policy page

    path('accounts/forget_password/',user_login.FORGET_PASSWORD,name="forget_password"),

   



]
# +static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL,document_root=settings.STATIC_ROOT)




