from pydantic import BaseModel

class ProductDescriptionRequest(BaseModel):
    product_description: str
