from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import redirect,render
from LMS_APP.models import Categories,Level,Lesson,Video,Requirements,What_you_learn,Author,Course,UserCourse,Payment  
from django.template.loader import render_to_string
from django.http import JsonResponse
from .settings import*
import razorpay
from time import time
from django.views.decorators.csrf import csrf_exempt





client=razorpay.Client(auth=(KET_ID,KEY_SECRET))


#this is base page
def BASE(request):
    return render(request,'base.html')



#this is home page(index page)
def HOME(request):
    category=Categories.objects.all().order_by('id')[0:5]
    course = Course.objects.filter(status = 'PUBLISH').order_by('-id')
    video=Video.objects.all()
    time_durations = Video.objects.aggregate(total=Sum('time_duration'))
    context={
        'category':category,
        'course':course,
        'video':video,
        'time_durations':time_durations,

    }
    return render(request,'main/home.html',context)



#this is single course page
def SINGLE_COURSE(request):
    category=Categories.objects.all().order_by('id')
    level=Level.objects.all()
    course = Course.objects.all()
    FreeCourse_count=Course.objects.filter(price = 0).count()
    PaidCourse_count=Course.objects.filter(price__gte=1).count()

    

    context={
        'category':category,
        'level':level,
        'course':course,
        'FreeCourse_count':FreeCourse_count,
        'PaidCourse_count':PaidCourse_count,
    }

   
    return render(request,'main/single_course.html',context)



#this is product filter data
def FILTER_DATA(request):
    categories = request.GET.getlist('category[]')
    level = request.GET.getlist('level[]')
    price = request.GET.getlist('price[]')
    #print(price)

    if price == ['PriceFree']:
        course = Course.objects.filter(price=0)
    elif price == ['PricePaid']:
       course = Course.objects.filter(price__gte=1)
    elif price == ['PriceAll']:
       course = Course.objects.all()
    elif categories:
       course = Course.objects.filter(category__id__in=categories).order_by('-id')
    elif level:
       course = Course.objects.filter(level__id__in = level).order_by('-id')
    else:
       course = Course.objects.all().order_by('-id')

    t = render_to_string('ajax/course.html', {'course': course})

    return JsonResponse({'data': t})





#this is contact-us page
def CONTACT(request):
    if request.method=="POST":
        name=request.POST.get('name')
        email=request.POST.get('email')
        message=request.POST.get('message')

        messages.success(request,'Your contact details are submited!')
  
  
    category=Categories.objects.all()
   
    
    context={
        'category':category,
    }

    return render(request,'main/contact_us.html',context)




def PRIVACY_POLICY(request):
    category=Categories.objects.all()

    context={
        'category':category,
    }
    return render(request,'main/privacy_policy.html',context)




#this is about-us page
def ABOUT(request):
    category=Categories.objects.all()

    context={
        'category':category,
    }
    return render(request,'main/about_us.html',context)



#this is search page
def SEARCH_COURSE(request):
    category=Categories.objects.all()
    query=request.GET.get('query')
    course=Course.objects.filter(title__icontains = query)
    #print(course)


    context={
        'course':course,
        'category':category,

    }

    return render(request,'search/search.html',context)

def SEARCH_MYCOURSE(request):
    category=Categories.objects.all()
    query=request.GET.get('query')
    course=Course.objects.filter(title__icontains = query)
    #print(course)


    context={
        'course':course,
        'category':category,

    }

    return render(request,'search/search_mycourse.html',context)


#this is course details page
def COURSE_DETAILS(request,slug):
    category=Categories.objects.all()
    time_durations = Video.objects.filter(course__slug = slug).aggregate(total=Sum('time_duration'))
    course=Course.objects.all()
    allcourse=Course.objects.all()
    video=Video.objects.all()
   
    course_id=Course.objects.get(slug = slug)
    cehck_enroll = None
    
    if request.user.is_authenticated:
        try:
            cehck_enroll=UserCourse.objects.get(user=request.user,course=course_id)
        except UserCourse.DoesNotExist:
            pass

    course=Course.objects.filter(slug = slug)
  
    if course.exists():
        course=course.first()
    else:
        return redirect('404')
    
    context={
        'course':course,
        'category':category,
        'time_durations':time_durations,
        'cehck_enroll':cehck_enroll,
        'video':video,
        'allcourse':allcourse,
    }
    
    return render(request,'course/course_details.html',context)




#this is watch_course
def WATCH_COURSE(request,slug):
    course=Course.objects.filter(slug = slug)
    lecture=request.GET.get('lecture')
    #video=Video.objects.all()
    video=Video.objects.filter(id = lecture).first()
    desc=Course.objects.all()
   

    if course.exists():
        course=course.first()
    else:
        return redirect('404')

    context={
        'course':course,
        'videos':video,  
        'desc':desc,
                 
        
    }
    return render(request,"course/watch_course.html",context)
    


#This is error page
def PAGE_NOT_FOUND(requst):
    category=Categories.objects.all()

    context={
        'category':category,
    }
    return render(requst,'error/404.html',context)





#this is checkout page
def CHECKOUT(request,slug):
    if not request.user.is_authenticated:
        messages.warning(request, 'Please login to proceed with checkout')
        return redirect('login')
        
    course=Course.objects.get(slug = slug)
    category=Categories.objects.all()
    action=request.GET.get('action')
    order=None

    if course.price == 0:
        course=UserCourse(
            user=request.user,
            course=course,
        )
        course.save()
        messages.success(request,'Course Are Successfully Enrolled !')
        return redirect('my_course')
    
    elif action == 'create_payment':
        if request.method == "POST":
            first_name=request.POST.get('first_name')
            last_name=request.POST.get('last_name')
            country=request.POST.get('country')
            address_1=request.POST.get('address_1')
            address_2=request.POST.get('address_2')
            city=request.POST.get('city')
            state=request.POST.get('state')
            postcode=request.POST.get('postcode')
            phone=request.POST.get('phone')
            email=request.POST.get('email')
            order_comments=request.POST.get('order_comments')

            amount_cal=course.price - (course.price * course.discount / 100 )
            amount=int(amount_cal) * 100
            currency="INR"
            notes={
                "name":f'{first_name} {last_name}',
                "country":country,
                "address":f'{address_1} {address_2}',
                "city":city,
                "state":state,
                "postcode":postcode,
                "phone":phone,
                "email":email,
                "order_comments":order_comments,
            }
            receipt=f"Skola-{int(time())}"
            order=client.order.create(
                {
                    'receipt':receipt,
                    'notes':notes,
                    'amount':amount,
                    'currency':currency,
                }
            )

            payment=Payment(
                course=course,
                user=request.user,
                order_id=order.get('id')
            )
            payment.save()

    context={
        'course':course,
        'category':category,
        'order':order,
    }
        
    return render(request,'checkout/checkout.html',context)





#this is my_course page
def MY_COURSE(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Please login to view your courses')
        return redirect('login')
        
    course=UserCourse.objects.filter(user=request.user)
    category=Categories.objects.all()

    context={
        'course':course,
        'category':category,
    }
    return render(request,'course/my_course.html',context)



#this is verify_payment
@csrf_exempt
def VERIFY_PAYMENT(request):   
    if request.method == "POST":
        data=request.POST
        try:
            client.utility.verify_payment_signature(data)
            razorpay_order_id=data['razorpay_order_id']
            razorpay_payment_id=data['razorpay_order_id']

            payment=Payment.objects.get(order_id=razorpay_order_id)
            payment.payment_id=razorpay_payment_id
            payment.status=True


            usercourse=UserCourse(
                user=payment.user,
                course=payment.course,
            )
            usercourse.save()
            payment.user_course=usercourse
            payment.save()

            context={
                'data':data,
                'payment':payment,                
            }

            return render(request,'verify_payment/success.html',context)
        except:
            return render(request,"verify_payment/fail.html")
        
    return render(request,"")







# lecture=request.GET.get('lecture')
    # course_id=Course.objects.get(slug=slug)
    # course=Course.objects.filter(slug=slug)

    # try:
    #     check_enroll=UserCourse.objects.get(user=request.user,course=course_id)
    #     video=Video.objects.get(id=lecture)
    #     if course.exists():
    #         course=course.first()
    #     else:
    #         return redirect('404')
    # except UserCourse.DoesNotExist:
    #     return redirect('404')
    
    # context={
    #     'course':course,
    #     'video':video,
    #     'lecture':lecture,
    #      'cehck_enroll':cehck_enroll,
    # }   


# course=Course.objects.filter(slug = slug)
#     lecture=request.GET.get('lecture')
#     video=Video.objects.filter(id = lecture)
#     print(video)

#     if course.exists():
#         course=course.first()
#     else:
#         return redirect('404')
    
#     context={
#         'course':course,
#         'video':video,
#     }




