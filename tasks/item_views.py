from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import TodoItem
from .item_serializers import TodoItemDetailSerializer


class TodoItemViewSet(viewsets.ModelViewSet):
    """Create, retrieve, update and delete items belonging to your own lists."""

    serializer_class = TodoItemDetailSerializer
    queryset = TodoItem.objects.none()
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return self.queryset
        return TodoItem.objects.filter(todolist__user=self.request.user).order_by("pk")
