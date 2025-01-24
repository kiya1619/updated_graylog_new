from django.urls import path
from .views import views
from .views.views import *
from underlog.views import logs_view, visualize, corelation, errorcategory,nginix_error, login, registration_view, DEBUG, general_logs,INFO,  source_category, CRITICAL, ERROR, authentication_error,  network_error, database_error, configuration_error, WARNING, storage_error

urlpatterns = [
path('logs/', logs_view.logs, name='logs'),
   path('', login.loginn ,name='loginn'),
   path('show/', visualize.show ,name='show'),
   path('errorcategory/', errorcategory.errorcategory ,name='errorcategory'),
   path('network/', network_error.network ,name='network'),
   path('database/', database_error.database ,name='database'),
   path('nginix_error/', nginix_error.nginix_error ,name='nginix_error'),
   path('general/', general_logs.general ,name='general'),
   path('auth/', authentication_error.auth ,name='auth'),
   path('configuration/', configuration_error.configuration ,name='configuration'),
   path('loginn/', login.loginn ,name='loginn'),
   path('profile/', profile ,name='profile'),
   path('register/', registration_view.register ,name='register'),
   path('source_cat/', source_category.source_cat ,name='source_cat'),
   path('Diskspaceerror/', storage_error.Diskspaceerror ,name='Diskspaceerror'),
   path('criticall/', CRITICAL.criticall ,name='criticall'),
   path('corelation/', corelation.new ,name='new'),
   path('error/', ERROR.high ,name='error'),
   path('warning/', WARNING.medium ,name='warning'),
   path('info/', INFO.low ,name='info'),
   path('debug/', DEBUG.debug ,name='debug'),
   path('export_logs/csv/<str:error_type>/', export_error_logs_csv, name='export_error_logs_csv'),
   
   path('export_level_logs/<str:log_level>/', export_level_log, name='export_level_log'),
   
   path('export_all_logs_csv/csv/all/', export_all_logs_csv, name='export_all_logs_csv'),
   path('logout/', views.logout_view, name='logout'),  # Define the logout URL
   path('accounts/login/', login.loginn, name='login'),  # Custom login view
   path('permission-denied/', views.permission_denied, name='permission_denied'),




   
   
]


