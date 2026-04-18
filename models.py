from pydantic import BaseModel

class Product(BaseModel):
    id:int | None=None
    name:str
    des:str
    price:float
    quantity:int