from django.urls import path

from . import views

app_name = 'products'

urlpatterns = [
    path('', views.product_list, name='list'),
    path('add/', views.add_product, name='add'),
    path('<int:pk>/', views.product_detail, name='detail'),
    path('<int:pk>/order/', views.place_order, name='place_order'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('all-orders/', views.view_all_orders, name='all_orders'),
    path('sales-report/', views.sales_report, name='sales_report'),
]
