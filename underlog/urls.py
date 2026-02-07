from django.urls import path
from .views import views
from underlog.views import (
    loginview,
    logs_view,
    visualize,
    corelation,
    errorcategory,
    nginix_error,
    visual2,
    registration_view,
    DEBUG,
    general_logs,
    INFO,
    visualtest,
    source_category,
    CRITICAL,
    ERROR,
    authentication_error,
    network_error,
    database_error,
    configuration_error,
    WARNING,
    storage_error,
)

urlpatterns = [

    # 🔐 Auth
    path('', loginview.loginn, name='loginn'),

    path('login/', loginview.loginn, name='loginn'),
    path('register/', registration_view.register, name='register'),

    # 🏠 Home / Dashboard

    path('dashboard/', visual2.show, name='dashboard'),

    # 📊 Logs
    path('logs/', logs_view.logs, name='logs'),
    path('show/', visualize.show, name='show'),

    # ⚠️ Error categories
    path('errorcategory/', errorcategory.errorcategory, name='errorcategory'),
    path('network/', network_error.network, name='network'),
    path('database/', database_error.database, name='database'),
    path('nginix-error/', nginix_error.nginix_error, name='nginix_error'),
    path('general/', general_logs.general, name='general'),
    path('auth/', authentication_error.auth, name='auth'),
    path('configuration/', configuration_error.configuration, name='configuration'),
    path('Diskspaceerror/', storage_error.Diskspaceerror, name='Diskspaceerror'),
    path('criticall/', CRITICAL.criticall, name='criticall'),

    # 📈 Other views
    path('corelation/', corelation.new, name='corelation'),
    path('source_cat/', source_category.source_cat, name='source_cat'),

    # 👤 Users
    path('users/', views.users, name='users'),
    path('userlist/', views.userlist, name='userlist'),
    path('profile/', views.profile, name='profile'),

    # 🧾 Log levels
    path('error/', ERROR.high, name='error'),
    path('warning/', WARNING.medium, name='warning'),
    path('info/', INFO.low, name='info'),
    path('debug/', DEBUG.debug, name='debug'),

    # 📤 Exports
    path('export-logs/csv/<str:error_type>/', views.export_error_logs_csv, name='export_error_logs_csv'),
    path('export-level/<str:log_level>/', views.export_level_log, name='export_level_log'),
    path('export-all/csv/', views.export_all_logs_csv, name='export_all_logs_csv'),

    # 🧪 Dashboards
    path('dashboard2/', visual2.show, name='dashboard2'),
    path('dashboardtest/', visualtest.log_dashboard, name='dashboardtest'),

    # logout
      path('logout/', loginview.logout_view, name='logout'),
]
