from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet,
    ProductViewSet,
    CartViewSet,
    CartItemViewSet,
    OrderViewSet,
    OrderItemViewSet,
    register,
    login,
    track_order,
)
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView
from .views import create_order

router = DefaultRouter()
router.register('categories', CategoryViewSet)
router.register('products', ProductViewSet)
router.register('cart', CartViewSet, basename='cart')
router.register('cart-items', CartItemViewSet, basename='cart-items')
router.register('orders', OrderViewSet, basename='orders')
router.register('order-items', OrderItemViewSet, basename='order-items')

urlpatterns = [
    # path('', include(router.urls)),


    # path('register/', register),
    # path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),


    path('', include(router.urls)), # ✅ all viewsets

    path('register/', register), # ✅ match frontend
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('login/', login),


    path('create-order/', create_order, name='create-order'),
    # urls.py
path("track-order/<str:order_number>/", track_order),
]