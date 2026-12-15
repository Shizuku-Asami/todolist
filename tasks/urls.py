from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import TodoListViewSet
from .item_views import TodoItemViewSet


router = DefaultRouter()
router.register(r"todolists", TodoListViewSet, basename="todolist")
router.register(r"todoitems", TodoItemViewSet, basename="todoitem")

urlpatterns = router.urls
