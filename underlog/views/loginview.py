from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib import messages
from underlog.models import useripaddress

def loginn(request):
    # 1️⃣ Redirect if user is already logged in
    if request.user.is_authenticated:
        return redirect('logs')  # or dashboard

    if request.method == 'POST':
        username = request.POST.get('username').lower()
        password = request.POST.get('password')

        # 2️⃣ Authenticate the user
        user = authenticate(username=username, password=password)

        if user is not None:
            # 3️⃣ Login the user
            auth_login(request, user)

            messages.success(request, "Welcome " + str(user.first_name).capitalize())

            # 4️⃣ Get client IP
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0]
            else:
                ip = request.META.get('REMOTE_ADDR')

            # 5️⃣ Save IP address
            useripaddress.objects.create(user=user, ipaddress=ip)

            # 6️⃣ Redirect to logs/dashboard
            return redirect('logs')
        else:
            # 7️⃣ Authentication failed
            messages.error(request, "Invalid username or password")
            return redirect('loginn')

    # 8️⃣ Render login page
    return render(request, 'temp/loginn.html')
def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('loginn')