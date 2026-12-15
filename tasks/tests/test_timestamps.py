from datetime import datetime, timezone
from unittest.mock import patch

import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from tasks.models import TodoItem, TodoList
from users.models import User


@pytest.mark.django_db
def test_list_and_item_timestamps():
    user = User.objects.create_user("owner@example.com", "test-password")
    created = datetime(2022, 4, 1, tzinfo=timezone.utc)
    updated = datetime(2022, 4, 2, tzinfo=timezone.utc)
    with patch("django.utils.timezone.now", return_value=created):
        todo = TodoList.objects.create(user=user, name="List")
        item = TodoItem.objects.create(todolist=todo, name="Item")
    with patch("django.utils.timezone.now", return_value=updated):
        for obj in (todo, item):
            obj.name = "Edited"
            obj.save()
            obj.refresh_from_db()
            assert obj.created_at == created
            assert obj.updated_at == updated


@pytest.mark.django_db(transaction=True)
def test_timestamp_migration_preserves_recorded_values():
    old = [("tasks", "0002_alter_todoitem_todolist_alter_todolist_user")]
    new = [("tasks", "0003_correct_timestamps")]
    executor = MigrationExecutor(connection)
    try:
        executor.migrate(old)
        apps = executor.loader.project_state(old).apps
        user = apps.get_model("users", "User").objects.create(email="migration@example.com")
        List = apps.get_model("tasks", "TodoList")
        Item = apps.get_model("tasks", "TodoItem")
        todo = List.objects.create(user=user, name="List")
        item = Item.objects.create(todolist=todo, name="Item")
        created = datetime(2022, 4, 1, tzinfo=timezone.utc)
        updated = datetime(2022, 4, 2, tzinfo=timezone.utc)
        for model, pk in ((List, todo.pk), (Item, item.pk)):
            model.objects.filter(pk=pk).update(created_at=updated, updated_at=created)

        MigrationExecutor(connection).migrate(new)
        for model, pk in ((TodoList, todo.pk), (TodoItem, item.pk)):
            obj = model.objects.get(pk=pk)
            assert obj.created_at == created
            assert obj.updated_at == updated

        executor = MigrationExecutor(connection)
        executor.migrate(old)
        apps = executor.loader.project_state(old).apps
        for name, pk in (("TodoList", todo.pk), ("TodoItem", item.pk)):
            obj = apps.get_model("tasks", name).objects.get(pk=pk)
            assert obj.created_at == updated
            assert obj.updated_at == created
    finally:
        MigrationExecutor(connection).migrate(new)
