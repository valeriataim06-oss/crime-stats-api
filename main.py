from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Справочник региональной статистики преступности")

# Числа условные. Они нужны только для демонстрации API.
records = [
    {"id": 1, "region": "Республика Татарстан", "year": 2020,
     "crime_count": 42000, "source": "Учебный пример", "status": "example"},
    {"id": 2, "region": "Республика Татарстан", "year": 2021,
     "crime_count": 43500, "source": "Учебный пример", "status": "example"},
    {"id": 3, "region": "Республика Татарстан", "year": 2022,
     "crime_count": 44800, "source": "Учебный пример", "status": "example"},
    {"id": 4, "region": "Самарская область", "year": 2022,
     "crime_count": 39000, "source": "Учебный пример", "status": "example"},
    {"id": 5, "region": "Нижегородская область", "year": 2022,
     "crime_count": 40000, "source": "Учебный пример", "status": "example"},
]


class RecordCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    region: str = Field(min_length=2, max_length=100)
    year: int = Field(ge=1900, le=2100)
    crime_count: int = Field(ge=0)
    source: str = Field(min_length=3, max_length=160)


@app.get("/crime-records")
def get_records(region: str | None = None, limit: int | None = Query(None, ge=1)):
    result = []
    for record in records:
        if region is None or record["region"].casefold() == region.strip().casefold():
            result.append(record)

    if limit is not None:
        return result[:limit]
    return result


@app.get("/crime-records/{record_id}")
def get_record(record_id: int):
    for record in records:
        if record["id"] == record_id:
            return record
    raise HTTPException(status_code=404, detail="Запись не найдена")


@app.post("/crime-records", status_code=201)
async def create_record(data: RecordCreate):
    # Записи пока не удаляются, поэтому следующий номер всегда свободен.
    new_id = len(records) + 1
    record = {
        "id": new_id,
        "region": data.region.strip(),
        "year": data.year,
        "crime_count": data.crime_count,
        "source": data.source.strip(),
        "status": "new",
    }
    records.append(record)
    return record
