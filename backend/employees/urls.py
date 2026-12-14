from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EmployeeViewSet, register, login

router = DefaultRouter()
router.register('employees', EmployeeViewSet)

urlpatterns = [
    path('register/', register),
    path('login/', login),
    path('', include(router.urls)),
]
