from pydantic import BaseModel, Field, field_validator

class Publisher(BaseModel):
    name: str
    city: str = "서울"


# 도서 등록 API
class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100)
    tags: list[str] = Field(default_factory=list)
    publisher: Publisher | None = None  # | (파이프)는 OR의 의미 publisher 이거나 None 이다.

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v


# ==========================================
# [추가 1] 리뷰 모델 및 메모리 리스트
# ==========================================

class ReviewCreate(BaseModel):
    book_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=200)


class ReviewResponse(ReviewCreate):
    id: int


reviews: list[ReviewResponse] = []

# ==========================================
# [추가 1] 끝
# ==========================================

# 온도 정보 응답 객체
class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    temperature: float
    time: str

