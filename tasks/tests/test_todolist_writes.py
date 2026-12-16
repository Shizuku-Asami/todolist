import pytest
from rest_framework.test import APIClient

from tasks.models import TodoItem, TodoList
from users.models import User


@pytest.fixture
def owner(db):
    return User.objects.create_user("owner@example.com", "test-password")


@pytest.fixture
def client(owner):
    client = APIClient()
    client.force_authenticate(owner)
    return client


@pytest.mark.django_db
def test_create_nested_json(client, owner):
    response = client.post("/todolists/", {
        "name": "List",
        "todoitem_todolist": [{"name": "Don't drop quotes", "is_done": True}],
    }, format="json")
    assert response.status_code == 201
    item = TodoItem.objects.get()
    assert item.name == "Don't drop quotes"
    assert item.is_done
    assert item.todolist.user == owner
    assert response.data["todoitem_todolist"][0]["todolist"] == item.todolist_id


@pytest.mark.django_db
def test_invalid_later_child_does_not_persist_parent_or_items(client):
    response = client.post("/todolists/", {
        "name": "List", "todoitem_todolist": [{"name": "Valid"}, {"name": ""}],
    }, format="json")
    assert response.status_code == 400
    assert not TodoList.objects.exists()
    assert not TodoItem.objects.exists()


@pytest.mark.django_db
def test_scalar_updates_preserve_owner_and_children(client, owner):
    other = User.objects.create_user("other@example.com", "test-password")
    todo = TodoList.objects.create(user=owner, name="Original")
    item = TodoItem.objects.create(todolist=todo, name="Keep")
    url = f"/todolists/{todo.pk}/"
    response = client.patch(url, {"name": "Changed", "user": other.pk}, format="json")
    assert response.status_code == 200
    response = client.put(url, {"name": "Full", "description": "Edited"}, format="json")
    assert response.status_code == 200
    todo.refresh_from_db()
    assert (todo.name, todo.description, todo.user_id) == ("Full", "Edited", owner.pk)
    assert TodoItem.objects.get(pk=item.pk).todolist_id == todo.pk
    assert client.patch(url, {"name": ""}, format="json").status_code == 400
    assert client.patch(url, {"todoitem_todolist": []}, format="json").status_code == 400
    client.force_authenticate(other)
    assert client.patch(url, {"name": "Forbidden"}, format="json").status_code == 404


@pytest.mark.django_db
def test_legacy_nested_form_rejected_without_writes(client):
    response = client.post("/todolists/", {"name": "List", "todoitem_todolist": "{'name': 'item'}"})
    assert response.status_code == 400
    assert not TodoList.objects.exists()
