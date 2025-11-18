'''
This file is used to logout,login,registarion 
to manage this parts
'''


from django.shortcuts import redirect,render
from django.contrib.auth.models import User
from django.contrib import messages #this is for message
from django.contrib.auth import authenticate,login,logout
from LMS_APP.EmailBackEnd import EmailBackEnd
from LMS_APP.models import*





#This is for registration
def REGISTER(request):
    category=Categories.objects.all()
    context={
        'category':category,
    }
    if request.method=="POST":
        username=request.POST.get('username')
        email=request.POST.get('email')
        password=request.POST.get('password')

        #check email
        if User.objects.filter(email=email).exists():
            messages.warning(request,'Email are Already Exists!')
            return redirect('register')
        
        
        #check username
        if User.objects.filter(username=username).exists():
            messages.warning(request,'Username are Already Exists!')
            return redirect('register')
        
        user=User(
            username=username,
            email=email,
        )
        user.set_password(password)
        user.save()
        return redirect('login')

    return render(request,'registration/register.html',context)





#This is for login 
def DOLOGIN(request):
    if request.method=="POST":
        email=request.POST.get('email')
        password=request.POST.get('password')

        user=EmailBackEnd.authenticate(request,username=email,password=password)

        if user!=None:
            login(request,user)
            return redirect('home')
        else:
            messages.error(request,"Email and Password Are Invalid !")
            return redirect('login')
        
#this is for logout
def LOGOUT(request):
    logout(request)
    return redirect('home')


#this is profile 
def PROFILE(request):
    category=Categories.objects.all()

    context={
        'category':category,
    }
    return render(request,'registration/profile.html',context)


def PROFILE_UPDATE(request):
    if request.method=="POST":
        username=request.POST.get('username')
        first_name=request.POST.get('first_name')
        last_name=request.POST.get('last_name')
        email=request.POST.get('email')
        password=request.POST.get('password')
       
        user_id=request.user.id

        user=User.objects.get(id=user_id)
        user.first_name=first_name
        user.last_name=last_name
        user.username=username
        user.email=email
        

        if password !=None and password !="":
            user.set_password(password)
        user.save()
        messages.success(request,'Profile Are Successfully Updated.')
        return redirect('profile')
    


    
def FORGET_PASSWORD(request):
    if request.method=="POST":
        email=request.POST.get('email')
        print('Email:',email)
        if User.objects.filter(email=email).exists():
            print("User exists")

        return render(request,"registration/password_reset_form.html")  
    return render(request,"registration/password_reset_form.html")

