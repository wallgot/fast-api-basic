
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pydantic import field_validator


app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")


books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]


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


@app.post("/books")
def create_book(book: BookCreate):
    # 클래스로 정의한 객체를 타입으로 쓴다. 베이스 모델인 pydantic이 검증한다.

    for b in books:  # 등록된 도서인지 검증
        if b["title"] == book.title:
            raise HTTPException(
                status_code=409,
                detail="기존 등록된 도서입니다."
            )

    # 신규 등록처리
    new_id = max([b['id'] for b in books], default=0) + 1

    # new_book = {"id": new_id, "title": book.title, "author": book.author, "year": book.year} #body에 들어가 있기 때문에 보안상 안전성이 올라감(안보임)

    new_book = {"id": new_id, **book.model_dump()}  # 추가할 속성이 여러개인 경우 쓰는 메소드
    books.append(new_book)

    return new_book


@app.get("/")
def read_root():
    return {"message": "FastAPI 첫 서버"}


@app.get("/health")
def health():
    # print('hello') 터미널에 찍힘
    return {"status:" "okay"}


@app.get("/info")
def info():
    return {"name": "도서 관리 API", "version": "0.1.0"}


@app.get("/books")
def list_books():
    # 유비콘 서버에 이런 기능이 있음을 등록하는 약속 데코레이터
    result = []
    for book in books:

        # 해당 도서에 등록된 리뷰 조회
        book_reviews = [
            {
                "rating": review.rating,
                "comment": review.comment
            }
            for review in reviews
            if review.book_id == book["id"]
        ]

        # 기존 도서 정보에 리뷰 정보 추가
        book_data = {
            **book,
            "reviews": book_reviews
        }

        result.append(book_data)

    return result

# 쿼리 파라미터(검색용)
@app.get("/books/search")
def search_books(keyword: str = ""):
    if not keyword:
        return books

    return [b for b in books if keyword in b['title']]  # 컴프리핸션


# 풀어서 작성한 예시
# result = []  # 조건에 맞는 책을 담을 빈 리스트 생성
# for b in books:  # books 리스트에서 책(딕셔너리)을 하나씩 꺼냄
#    if keyword in b['title']:  # 책 제목('title')에 검색어(keyword)가 포함되어 있다면
#        result.append(b)  # 결과 리스트에 해당 책을 추가


# 다중 쿼리 파라미터
@app.get("/books/filter")
def filter_books(author: str = "", sort: str = ""):
    result = books

    if author:
        result = [b for b in result if b["author"] == author]  # 리스트 컴프리헨션 >> 풀어서 코딩한 버전 필요

    if sort == "year":
        result = sorted(result, key=lambda b: b['year'])

    return result


# 경로 파라미터
@app.get("/books/{book_id}")
def read_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book

    # return {"error": "not found"}
    raise HTTPException(
        status_code=404,
        detail="도서를 찾을 수 없습니다"
    )


# ==========================================
# [추가 2] 리뷰 등록 API
# ==========================================

@app.post(
    "/reviews",
    response_model=ReviewResponse,
    status_code=201
)
def create_review(review: ReviewCreate):

    # 리뷰를 등록할 도서가 존재하는지 확인
    if not any(book["id"] == review.book_id for book in books):
        raise HTTPException(
            status_code=404,
            detail="도서를 찾을 수 없습니다"
        )

    # 신규 리뷰 ID 생성 및 리뷰 객체 생성
    new_review = ReviewResponse(
        id=len(reviews) + 1,
        **review.model_dump()
    )

    # 메모리 리스트에 리뷰 저장
    reviews.append(new_review)

    return new_review


# ==========================================
# [추가 3] 특정 도서의 리뷰 조회 API
# ==========================================

@app.get(
    "/books/{book_id}/reviews",
    response_model=list[ReviewResponse]
)
def list_book_reviews(book_id: int):

    # 조회할 도서가 존재하는지 확인
    if not any(book["id"] == book_id for book in books):
        raise HTTPException(
            status_code=404,
            detail="도서를 찾을 수 없습니다"
        )

    # 해당 도서에 등록된 리뷰만 반환
    return [
        review for review in reviews
        if review.book_id == book_id
    ]

# ==========================================
# 리뷰 기능 추가 끝
# ==========================================


# 동기 비동기 차이 체감
import asyncio
import time


@app.get("/slow-async")
async def slow_async():
    await asyncio.sleep(3)
    return {"type": "async", "message": "3초 대기 완료"}


@app.get("/slow-block")
async def slow_block():
    time.sleep(3)
    return {"type": "block", "message": "3초 대기 완료"}

