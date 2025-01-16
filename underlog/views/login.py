
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages


def loginn(request):
    if request.method == 'POST':
        username = request.POST.get('username').lower()
        password = request.POST.get('password')
        
        # Authenticate the user
        user = authenticate(username=username, password=password)
        
        if user is not None:            
            login(request, user)  # Pass both request and user here
            messages.success(request, "Welcome " + str(user.first_name).capitalize() )
            return redirect('logs')  # Replace 'logs' with the name of your redirect target
        else:
            messages.error(request, "Invalid username or password   ")
            return redirect('loginn')  # Redirect back to login if authentication fails
   
    return render(request, 'temp/loginn.html')
