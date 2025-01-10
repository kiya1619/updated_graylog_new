# middleware.py

from datetime import datetime, timedelta
from django.conf import settings
from django.shortcuts import redirect
from django.contrib import messages

class AutoLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            last_activity = request.session.get('last_activity')
            now = datetime.now()

            if last_activity:
                last_activity_time = datetime.strptime(last_activity, "%Y-%m-%d %H:%M:%S")
                if now - last_activity_time > timedelta(seconds=settings.SESSION_COOKIE_AGE):
                    from django.contrib.auth import logout
                    logout(request)

                    messages.info(request, "Session timeout login again "  )
                    return redirect('loginn')  # Adjust to your login URL

            # Update session with current timestamp
            request.session['last_activity'] = now.strftime("%Y-%m-%d %H:%M:%S")

        response = self.get_response(request)
        return response
