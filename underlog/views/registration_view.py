
from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

def register(request):
    if request.method == 'POST':
        first_name = request.POST.get('firstname')
        last_name = request.POST.get('lastname')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmpassword')

        #print(first_name, last_name, username, email, password)
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('register')
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('register')
        user = User.objects.create_user(username=username, password=password, email=email, first_name = first_name, last_name = last_name)
        
        user.save()
        messages.success(request, "Registration success ")
      

            

    return render(request, 'temp/register.html')