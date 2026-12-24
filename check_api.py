"""Запускайте на свежем экземпляре API. Проверка добавит две учебные записи."""
import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "http://127.0.0.1:8000/crime-records"


def request(path="", data=None):
    if data is None:
        req = Request(BASE + path)
    else:
        body = json.dumps(data).encode("utf-8")
        req = Request(BASE + path, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=5) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


def ids(records):
    return [record["id"] for record in records]


def main():
    status, records = request()
    assert status == 200 and ids(records) == [1, 2, 3, 4, 5]
    assert all(len(record) == 6 for record in records)
    fragment = "?" + urlencode({"region": "республика татарстан"})
    status, filtered = request(fragment)
    assert status == 200 and ids(filtered) == [1, 2, 3]
    assert ids(request(fragment + "&limit=2")[1]) == [1, 2]
    assert ids(request("?limit=2")[1]) == [1, 2]
    assert request("?region=Unknown") == (200, [])
    assert request("/1") == (200, records[0])
    assert request("/999") == (404, {"detail": "Запись не найдена"})

    data = {"region": "Самарская область", "year": 2021,
            "crime_count": 38000, "source": "Учебный пример"}
    status, added = request(data=data)
    assert status == 201 and added == dict(data, id=6, status="new")
    status, other = request(data=dict(data, year=2020, id=999, status="published"))
    assert status == 201 and other["id"] == 7 and other["status"] == "new"
    assert request("/6") == (200, added)
    assert ids(request()[1]) == [1, 2, 3, 4, 5, 6, 7]

    for invalid in [dict(data, region="А"), dict(data, source=" "),
                    dict(data, source="x" * 161), dict(data, year="не год"),
                    dict(data, crime_count=-1), {"region": "Самарская область"}]:
        assert request(data=invalid)[0] == 422
    assert request("?limit=0")[0] == 422
    assert len(request()[1]) == 7
    print("Все проверки пройдены: 200, 201, 404, 422.")


if __name__ == "__main__":
    main()
