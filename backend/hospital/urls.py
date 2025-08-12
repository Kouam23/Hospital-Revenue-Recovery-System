from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

router = DefaultRouter()
router.register(r'patients', views.PatientViewSet)
router.register(r'coverages', views.CoverageViewSet)
router.register(r'debts', views.DebtViewSet)
router.register(r'follow-ups', views.FollowUpViewSet)
router.register(r'recoveries', views.RecoveryViewSet)
router.register(r'reports', views.ReportViewSet)
router.register(r'settings', views.SettingsViewSet, basename='settings')
router.register(r'dashboard', views.DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] 