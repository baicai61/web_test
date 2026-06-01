from pydantic import BaseModel


class CreateOrderRequest(BaseModel):
    course_ids: list[int]


class MockPayRequest(BaseModel):
    order_no: str
