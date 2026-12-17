import os

from parcelflow.service import ParcelService
from parcelflow.storage import JsonStorage
from parcelflow.web import create_app

app = create_app(
    ParcelService(JsonStorage(os.environ.get("PARCELFLOW_DB", "data.json")))
)

if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", "5000")))
