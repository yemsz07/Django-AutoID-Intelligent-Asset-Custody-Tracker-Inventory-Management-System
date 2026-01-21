from django.urls import path
from . import views

urlpatterns = [
    #Class Based Views & Function Based Views
    path('', views.ProductListView.as_view(), name='product_list'),
    path('add/', views.product_add, name='product_add'),
    path('edit/<int:pk>/', views.product_edit, name='product_edit'),
    path('delete/<int:pk>/', views.ProductDeleteView.as_view(), name='product_delete'),
    path('borrow/', views.borrow_product, name='borrow_product'), 
    path('onloan/', views.loan_list, name='loan_list'),
    path('mark_returned/<int:pk>/', views.mark_returned, name='mark_returned'),

    #DRF API
    path("post/", views.drf_product_list, name="post_list"),
    path("post/<int:pk>/", views.drf_product_detail, name="post_detail"),
]