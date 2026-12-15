import pytest
from rest_framework.test import APIClient

from tasks.models import TodoItem, TodoList
from users.models import User


@pytest.fixture
def setup_items(db):
    owner = User.objects.create_user("owner@example.com", "test-password")
    other = User.objects.create_user("other@example.com", "test-password")
    own_list = TodoList.objects.create(user=owner, name="Mine")
    other_list = TodoList.objects.create(user=other, name="Other")
    other_item = TodoItem.objects.create(todolist=other_list, name="Private")
    client = APIClient()
    client.force_authenticate(owner)
    return client, own_list, other_list, other_item


def test_item_crud(setup_items):
    client, own_list, _, _ = setup_items
    response = client.post("/todoitems/", {"todolist": own_list.pk, "name": "New"}, format="json")
    assert response.status_code == 201
    pk = response.data["id"]
    url = f"/todoitems/{pk}/"
    assert client.get(url).status_code == 200
    assert [item["id"] for item in client.get("/todoitems/").data] == [pk]
    assert client.patch(url, {"is_done": True}, format="json").status_code == 200
    assert TodoItem.objects.get(pk=pk).is_done
    response = client.put(url, {"todolist": own_list.pk, "name": "Updated", "description": "Edited"}, format="json")
    assert response.status_code == 200
    assert TodoItem.objects.get(pk=pk).name == "Updated"
    assert client.get(f"/todolists/{own_list.pk}/").data["todoitem_todolist"][0]["id"] == pk
    assert client.delete(url).status_code == 204
    assert not TodoItem.objects.filter(pk=pk).exists()


def test_other_users_items_are_inaccessible(setup_items):
    client, own_list, other_list, other_item = setup_items
    url = f"/todoitems/{other_item.pk}/"
    assert client.get("/todoitems/").data == []
    assert client.get(url).status_code == 404
    assert client.patch(url, {"name": "Forbidden"}, format="json").status_code == 404
    assert client.put(url, {"todolist": own_list.pk, "name": "Forbidden"}, format="json").status_code == 404
    assert client.delete(url).status_code == 404
    assert client.post("/todoitems/", {"todolist": other_list.pk, "name": "Forbidden"}, format="json").status_code == 400
    other_item.refresh_from_db()
    assert other_item.name == "Private"
    assert TodoItem.objects.count() == 1


def test_item_parent_is_immutable(setup_items):
    client, own_list, other_list, _ = setup_items
    item = TodoItem.objects.create(todolist=own_list, name="Keep")
    second_list = TodoList.objects.create(user=own_list.user, name="Second")
    url = f"/todoitems/{item.pk}/"
    for parent in (second_list, other_list):
        assert client.patch(url, {"todolist": parent.pk}, format="json").status_code == 400
    assert client.patch(url, {"name": ""}, format="json").status_code == 400
    item.refresh_from_db()
    assert item.todolist_id == own_list.pk


def test_item_routes_require_authentication():
    client = APIClient()
    assert client.get("/todoitems/").status_code == 401
    assert client.post("/todoitems/", {}, format="json").status_code == 401
