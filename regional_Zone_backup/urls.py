"""
URL configuration for regional_Zone project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from regions.views import zone_overview_data,home,zone_overview,zone_detailed_info,state_data,state_details,distric_name

urlpatterns = [
    path('admin/', admin.site.urls),
    path('zone/overview/', zone_overview_data),
    path('', home),
    
    # SPECIFIC PATTERNS FIRST
    path('api_state/<str:state_name>/', state_data, name='state_data'),
    path('api/state_details', state_details, name='state_details'),
    path('api/zone_detailed_info', zone_detailed_info, name='zone_detailed_info'),
    path('api/distric_name/<str:state_name>/', distric_name, name='distric_name'),
    # GENERIC PATTERNS LAST
    path('<str:zone_name>/', zone_overview, name='zone_name'),  # Now only catches actual zones
]

#     path('', include('regions.urls')),
# }

