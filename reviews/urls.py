
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("products/add/", views.add_product, name="add_product"),

    path(
        "products/<int:product_id>/edit/",
        views.edit_product,
        name="edit_product"
    ),

    path(
        "products/<int:product_id>/delete/",
        views.delete_product,
        name="delete_product"
    ),
    path(
        "products/<int:product_id>/analyzer/",
        views.live_analyzer,
        name="live_analyzer"
    ),

    path(
        "products/<int:product_id>/",
        views.product_detail,
        name="product_detail"
    ),
    path(
        "products/<int:product_id>/upload-csv/",
        views.upload_reviews_csv,
        name="upload_reviews_csv"
    ),

]
