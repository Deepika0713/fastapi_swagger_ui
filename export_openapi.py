
import yaml

from app.main import app

openapi_schema = app.openapi()

with open("openapi.yaml", "w", encoding="utf-8") as file:
    yaml.safe_dump(
        openapi_schema,
        file,
        sort_keys=False,
        allow_unicode=True,
    )

print("OpenAPI specification exported successfully!")
