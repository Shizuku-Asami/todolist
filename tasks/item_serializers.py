from rest_framework import serializers

from .models import TodoList
from .serializers import TodoItemSerializer


class TodoItemDetailSerializer(TodoItemSerializer):
    todolist = serializers.PrimaryKeyRelatedField(queryset=TodoList.objects.none())

    class Meta(TodoItemSerializer.Meta):
        read_only_fields = ["id"]

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request is not None and request.user.is_authenticated:
            fields["todolist"].queryset = TodoList.objects.filter(user=request.user)
        return fields

    def validate_todolist(self, value):
        if self.instance is not None and self.instance.todolist_id != value.pk:
            raise serializers.ValidationError("An item's parent list cannot be changed.")
        return value
