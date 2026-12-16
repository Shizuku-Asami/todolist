from django.db import transaction
from rest_framework import serializers

from .models import TodoList, TodoItem


class TodoItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = TodoItem
        read_only_fields = ["todolist"]
        fields = [
            "todolist",
            "name",
            "description",
            "is_done",
            "due_date",
            "created_at",
            "updated_at",
        ]


class TodoListSerializer(serializers.ModelSerializer):
    todoitem_todolist = TodoItemSerializer(many=True, required=False)

    class Meta:
        model = TodoList
        fields = "__all__"
        read_only_fields = ["user"]

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("todoitem_todolist", [])
        todolist = TodoList.objects.create(**validated_data)
        for item in items:
            TodoItem.objects.create(todolist=todolist, **item)
        return todolist

    def validate(self, attrs):
        if hasattr(self.initial_data, "getlist") and "todoitem_todolist" in self.initial_data:
            raise serializers.ValidationError({
                "todoitem_todolist": "Send nested items as application/json."
            })
        if self.instance is not None and "todoitem_todolist" in attrs:
            raise serializers.ValidationError({
                "todoitem_todolist": "Nested item updates are not supported."
            })
        return attrs
