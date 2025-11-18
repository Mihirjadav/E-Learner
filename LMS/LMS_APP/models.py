from django.db import models
from django.utils.text import slugify
from django.db.models.signals import pre_save
from django.contrib.auth.models import User
from django import forms
from django.utils import timezone


# Create your models here.


#categories model(table)
class Categories(models.Model):
    icon=models.CharField(max_length=500,null=True)
    name=models.CharField(max_length=200)

    def __str__(self):
        return self.name
    
   
    '''
    def get_all_category(self):
        return Categories.objects.all().order_by('id')
    '''
    


#Author model
class Author(models.Model):
    author_profile=models.ImageField(upload_to="",null=True)
    name=models.CharField(max_length=100,null=True)
    about_author=models.TextField()
    designation=models.CharField(max_length=100,null=True)

    def __str__(self):
        return self.name
    



#level model
class Level(models.Model):
    name=models.CharField(max_length=100)
    
    def __str__(self):
        return self.name


#language model
class Language(models.Model):
    language=models.CharField(max_length=100)


    def __str__(self):
        return self.language



#course model
class Course(models.Model):
    STATUS = (
        ('PUBLISH','PUBLISH'),
        ('DRAFT', 'DRAFT'),
    )

    featured_image=models.ImageField(upload_to="",null=True)
    featured_video=models.CharField(max_length=300,null=True)
    title=models.CharField(max_length=500)
    created_at=models.DateField(auto_now=True)
    author=models.ForeignKey(Author,on_delete=models.CASCADE,null=True)
    category=models.ForeignKey(Categories,on_delete=models.CASCADE)
    level=models.ForeignKey(Level,on_delete=models.CASCADE,null=True)
    description=models.TextField()
    price=models.IntegerField(null=True,default=0)
    discount=models.IntegerField(null=True)
    slug=models.SlugField(default='',max_length=500,null=True,blank=True)
    status=models.CharField(choices=STATUS,max_length=100,null=True)
    language=models.ForeignKey(Language,on_delete=models.CASCADE,null=True)
    deadline=models.CharField(max_length=100,null=True)
    certificate=models.CharField(max_length=10,null=True)

    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("course_details", kwargs={'slug' : self.slug})
    
    @property
    def final_price(self):
        if self.discount:
            return self.price - (self.price * self.discount / 100)
        return self.price
    
    @property
    def total_duration(self):
        videos = Video.objects.filter(course=self)
        return sum(video.time_duration for video in videos)
    
    @property
    def total_lessons(self):
        return Lesson.objects.filter(course=self).count()
    
    @property
    def total_videos(self):
        return Video.objects.filter(course=self).count()
    
    @property
    def is_enrolled(self, user):
        return UserCourse.objects.filter(user=user, course=self).exists()
    
    @property
    def progress(self, user):
        if self.is_enrolled(user):
            total_videos = self.total_videos
            watched_videos = Video.objects.filter(course=self, watched=True).count()
            return (watched_videos / total_videos) * 100 if total_videos > 0 else 0
        return 0
    
    def update_rating(self, new_rating):
        self.total_ratings = self.total_ratings or 0
        self.rating = self.rating or 0.0
        self.total_ratings += 1
        self.rating = ((self.rating * (self.total_ratings - 1)) + new_rating) / self.total_ratings
        self.save()
    
    def increment_enrollments(self):
        self.total_enrollments = self.total_enrollments or 0
        self.total_enrollments += 1
        self.save()
    
    class Meta:
        ordering = ['-created_at']




#create slug function
def create_slug(instance, new_slug=None):
    slug = slugify(instance.title)
    if new_slug is not None:
        slug = new_slug
    qs = Course.objects.filter(slug=slug).order_by('-id')
    exists = qs.exists()
    if exists:
        new_slug = "%s-%s" % (slug, qs.first().id)
        return create_slug(instance, new_slug=new_slug)
    return slug


def pre_save_post_receiver(sender, instance, *args, **kwargs):
    if not instance.slug:
        instance.slug = create_slug(instance)

pre_save.connect(pre_save_post_receiver, Course)





#What_you_will_learn modal
class What_you_learn(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE)
    points=models.CharField(max_length=500)


    def __str__(self):
        return self.points




#Requirements modal
class Requirements(models.Model):
    Course=models.ForeignKey(Course,on_delete=models.CASCADE)
    points=models.CharField(max_length=500)

    def __str__(self):
        return self.points
    
    


    
#Lesson modal
class Lesson(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE)
    name=models.CharField(max_length=200)

    def __str__(self):
        return self.name + " - " + self.course.title




#video modal
class Video(models.Model):
    serial_number=models.IntegerField(null=True)
    thumbnail=models.ImageField(upload_to="",null=True)
    course=models.ForeignKey(Course,on_delete=models.CASCADE)
    lesson=models.ForeignKey(Lesson,on_delete=models.CASCADE)
    title=models.CharField(max_length=100)
    youtube_id=models.CharField(max_length=1000)
    time_duration=models.IntegerField(default=True)
    preview=models.BooleanField(default=False)

    def __str__(self):
        return self.title
    
    def increment_views(self):
        self.views += 1
        self.save()
    
    def update_progress(self, position):
        self.last_played_position = position
        if position >= 0.9:  # Consider video completed if watched 90% or more
            self.is_completed = True
        self.save()
    
    @property
    def duration_formatted(self):
        hours = self.time_duration // 3600
        minutes = (self.time_duration % 3600) // 60
        seconds = self.time_duration % 60
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    class Meta:
        ordering = ['serial_number']




#Usercourse  modal
class UserCourse(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    course=models.ForeignKey(Course,on_delete=models.CASCADE)
    paid=models.BooleanField(default=0)
    date=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.first_name + " - " + self.course.title




#payment modal
class Payment(models.Model):
    order_id=models.CharField(max_length=100,null=True,blank=True)
    payment_id=models.CharField(max_length=100,null=True,blank=True)
    user_course=models.ForeignKey(UserCourse,on_delete=models.CASCADE,null=True)
    user=models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    course=models.ForeignKey(Course,on_delete=models.CASCADE,null=True)
    date=models.DateField(auto_now_add=True)
    status=models.BooleanField(default=False)
    

    def __str__(self):
        return self.user.first_name + " -- "  + self.course.title
    



