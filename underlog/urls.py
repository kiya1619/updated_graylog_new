from django.urls import path
from . import views
from .views import *

urlpatterns = [
    path('logs/', logs, name='logs'),
    path('', loginn ,name='loginn'),
    path('show/', show ,name='show'),
   path('errorcategory/', errorcategory ,name='errorcategory'),
   path('network/', network ,name='network'),
   path('database/', database ,name='database'),
   path('general/', general ,name='general'),
   path('auth/', auth ,name='auth'),
   path('configuration/', configuration ,name='configuration'),
   path('loginn/', loginn ,name='loginn'),
   path('register/', register ,name='register'),
   path('source_cat/', source_cat ,name='source_cat'),
   path('Diskspaceerror/', Diskspaceerror ,name='Diskspaceerror'),
   path('criticall/', criticall ,name='criticall'),
   path('high/', high ,name='high'),
   path('medium/', medium ,name='medium'),
   path('low/', low ,name='low'),
   path('export_logs/csv/<str:error_type>/', export_error_logs_csv, name='export_error_logs_csv'),
   path('export_all_logs_csv/csv/all/', export_all_logs_csv, name='export_all_logs_csv'),
   path('logout/', views.logout_view, name='logout'),  # Define the logout URL
    path('accounts/login/', views.loginn, name='login'),  # Custom login view
        path('permission-denied/', views.permission_denied, name='permission_denied'),




   
   
]


