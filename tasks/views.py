from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .serializers import TodoListSerializer
from .models import TodoList
from .permissions import IsOwner


class TodoListViewSet(viewsets.ModelViewSet):
    serializer_class = TodoListSerializer
    queryset = TodoList.objects.all()
    permission_classes = [IsAuthenticated, IsOwner]

    def perform_create(self, serializer):
        return serializer.save(user=self.request.user)

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user.id)
