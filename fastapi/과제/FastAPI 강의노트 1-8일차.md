# FastAPI 강의 노트 (1~8일차)

> 📅 2026.12.01 ~ 12.10 · 강의: **FastAPI를 활용한 인공지능 모델 서빙**
>
> **과정 목표**: FastAPI로 자체 AI 모델과 OpenAI API를 실제 서비스 형태로 설계·구현·배포하는 AI 모델 서빙 역량 갖추기
>
> **표기**: 일반 글은 필기와 PPT 내용 · 💡 **추가 설명**은 이해를 돕기 위해 덧붙인 비유와 설명(강의에서 직접 다룬 내용은 아님)

---

## 🗺️ 한눈에 보는 흐름

| 일차 | PPT 단원 | 주제 | 한 줄 요약 |
| --- | --- | --- | --- |
| 1일차 | FastAPI 기초 | 환경 설정 · 첫 서버 | 가상환경, `fastapi dev`, 데코레이터, Swagger |
| 2일차 | FastAPI 기초 | 경로 · 타입 힌트 · Pydantic | 고정 경로 먼저, 타입 힌트, 클래스로 데이터 검사 |
| 3일차 | FastAPI 기초 | 데이터베이스와 ORM | 왜 DB가 필요한지, SQLAlchemy 기본 구조 |
| 4일차 | FastAPI 기초 | DB CRUD · BackgroundTasks | `select`/`where`, `POST`, 응답 후 뒤에서 일 처리 |
| 5일차 | 비동기 프로그래밍 | asyncio 기초 | 코루틴, `async`/`await`, 스레드 풀 |
| 6일차 | 비동기 · ML 모델 서빙 | 이벤트 루프 · CRUD 완성 · 모델 준비 | 블로킹, lifespan, PATCH/DELETE, 모델 다운로드 |
| 7일차 | ML 모델 서빙 | 로컬 LLM · 스트리밍 | llama-cpp 추론, 제너레이터 + `yield` |
| 8일차 | OpenAI API 활용 | LLM 서버 · OpenAI API | `app.state`, 의존성 주입, 컨텍스트, OpenAI 스트리밍 |

```mermaid
flowchart LR
    A[1~2일차<br/>FastAPI 기초] --> B[3~4일차<br/>DB 연결 · CRUD]
    B --> C[5~6일차<br/>비동기]
    C --> D[6~7일차<br/>로컬 LLM 서빙]
    D --> E[8일차<br/>OpenAI API]
```

---

## 1일차 · 환경 설정과 첫 서버

### FastAPI란?
**Python 기반의 고성능 웹 API 프레임워크**예요.

| 주요 특징 | 언제 쓰나? |
| --- | --- |
| 빠른 성능 (Starlette 기반) | 백엔드 API 서버 |
| 타입 힌트 기반 자동 검증 | AI / ML 모델 서빙 |
| 자동 API 문서 (Swagger) | |

**다른 프레임워크와 비교**

| 프레임워크 | 특징 | 주요 용도 |
| --- | --- | --- |
| Django | 기능 많음, 배터리 포함, 높은 러닝 커브 | 대규모 웹 서비스 |
| Flask | 가벼움, 자유도 높음 | 소규모 서비스 |
| **FastAPI** | 빠름, 타입 힌트 기반, 자동 API 문서, 비동기 지원 | API 서버, ML/AI 서빙 |

> 💡 **추가 설명**: API는 "주문 창구"예요. 손님(클라이언트)이 정해진 양식으로 주문(요청)하면 주방(서버)이 음식(응답)을 내줘요. FastAPI는 이 창구를 빠르고 쉽게 만들어 주는 도구예요.

### 파이썬 설치와 확인

| 하는 일 | Mac | Windows |
| --- | --- | --- |
| 설치 | `brew install python@3.14` | python.org에서 설치, **[v] Add to PATH** 체크 |
| 버전 확인 | `python3.14 --version` | `python --version` |
| 설치 위치 확인 | `which python3.14` | `where.exe python` |

- Python **3.10 이상**이 필요해요.
- 새 버전을 설치해도 **이전 버전은 지워지지 않고** 따로 남아 있어요.

### 라이브러리와 가상환경
- **라이브러리**: 특수한 기능을 가져다 쓰는 코드 뭉치예요. 도서관에서 책을 빌리듯 빌려 써요.
- **가상환경**: 프로젝트마다 라이브러리(numpy, FastAPI 등)가 **섞이지 않게** 따로 담는 공간이에요.
  - 아나콘다를 쓰면 터미널 앞에 `(base)`가 떠요. 실습 전에는 `conda deactivate`로 꺼 주세요.

> 💡 **추가 설명**: 가상환경은 "프로젝트별 필통"이에요. A 프로젝트는 연필 2B, B 프로젝트는 4B를 써야 할 때 필통을 나눠 두면 서로 꼬이지 않아요.

### 새 프로젝트를 시작할 때 순서

```bash
python3.14 -m venv .venv          # 1. 가상환경 만들기 (.venv는 관례적인 이름)
source .venv/bin/activate         # 2. 활성화 (Mac)
# .venv\Scripts\Activate.ps1      #    활성화 (Windows)
pip install "fastapi[standard]"   # 3. FastAPI 설치
code .                            # 4. 현재 폴더를 VSCode로 열기
deactivate                        # (끌 때) 가상환경 비활성화
```

- 이름 앞의 `.`은 **숨김 파일/폴더**로 만든다는 뜻이에요. `ls -al`로 확인할 수 있어요.
- 활성화되면 터미널 앞에 `(.venv)`가 보여요.
- `pip install`을 하면 비어 있던 가상환경 폴더에 라이브러리 파일이 실제로 채워져요. 한 번에 많은 파일이 깔리니 가상환경으로 나눠야 충돌이 안 나요.

### 클래스(class)
**공통의 성질을 가진 데이터를 묶어 정의한 것**이에요.
- 예: 비행기 좌석 등급(퍼스트, 비즈니스, 이코노미)마다 가격·서비스·좌석 크기가 달라요.
- 프로그램 목적에 맞게 **어떤 데이터가 필요한지 생각해서** 클래스를 만들어야 해요.
- 바이브 코딩을 하더라도 "이 정보는 필요 없으니 빼고 이걸 넣어줘"라고 말할 줄 알아야 해요.

### FastAPI 기본 구조

```python
from fastapi import FastAPI

app = FastAPI()          # FastAPI 인스턴스를 app이라는 변수에 할당

@app.get("/")            # GET / 요청이 오면 아래 함수를 실행
def root():
    return {"message": "Hello FastAPI"}
```

- `fastapi dev`: **개발 서버를 실행**하는 명령어 (`main.py`를 중심으로 동작)
- **라우팅(Routing)**: 길 찾기. 요청 주소를 보고 어떤 함수가 처리할지 연결해 줘요.
- 에러가 나면 **터미널 로그**에 어떤 종류의 에러인지 나와요. 로그 보는 연습을 많이 해야 해요.

### 데코레이터(Decorator)
**함수를 감싸서, 원래 함수의 실행 전/후에 공통 로직을 추가하는 문법**이에요. 중복 코드를 없애고 기능을 선언적으로 표현할 수 있어요.

```python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        print("before")
        result = func(*args, **kwargs)
        print("after")
        return result
    return wrapper

@my_decorator
def hello():
    print("hello")      # 실행 결과: before → hello → after
```

- **FastAPI에서의 역할**: `@app.get("/")`은 함수를 **HTTP 엔드포인트로 등록**해요. → `GET /` 요청이 오면 `root` 함수가 실행돼요.

### 자동 API 문서

| 문서 | 주소 |
| --- | --- |
| Swagger UI | `http://localhost:8000/docs` |
| ReDoc | `http://localhost:8000/redoc` |

> 💡 **추가 설명**: Swagger(`/docs`)에서는 주소를 직접 치지 않고 버튼으로 API를 테스트할 수 있어요. 경로 오타를 피하기 좋아요.

### 숫자 범위 검사 키워드

| 키워드 | 뜻 | 기호 |
| --- | --- | --- |
| `ge` | greater than or equal to | ≥ (이상) |
| `gt` | greater than | > (초과) |
| `le` | less than or equal to | ≤ (이하) |
| `lt` | less than | < (미만) |

---

## 2일차 · 경로, 타입 힌트, Pydantic

### Path Parameter (경로 매개변수)
**URL 경로 자체에 포함되는 값**이에요. "리소스를 식별"할 때 가장 자주 써요. (예: `/users/3`, `/posts/1`)

```python
@app.get("/posts/{post_id}", summary="상세 게시물 조회 API")
def get_post_handler(
    post_id: int = Path(ge=1, lt=3),   # 1 이상 3 미만만 허용
):
    return posts[post_id - 1]
```

- `{post_id}`: 경로에서 값을 꺼내 변수로 받아요.
- `post_id: int`: 타입 힌트로 **자동 검증**돼요.
  - `/posts/1` → 성공 / `/posts/abc` → **422 에러**(검증 실패)
  - Swagger 문서에도 타입 정보가 자동으로 반영돼요.
- `Path(...)`의 옵션: `ge=1`(1 이상), `description="설명"`(Swagger에 표시), `...`(필수값 표시)
- 함수가 실행되기 **전에** 값을 검사해서 잘못된 값이면 바로 돌려보내요(얼리 리턴 패턴).

### ⭐ 라우트는 선언 순서가 중요해요
`/posts/search`를 `/posts/{post_id}`보다 **뒤에** 선언하면, `search`라는 글자가 `post_id`로 들어가서 "int가 아니다" 에러가 나요.

| 구분 | 예 | 특징 |
| --- | --- | --- |
| 고정 경로 | `/posts/search` | 글자가 정확히 일치해야 함 |
| 동적(변수) 경로 | `/posts/{post_id}` | 아무 값이나 받음 |

👉 **고정 경로를 먼저, 변수 경로를 나중에** 선언해요.

> 💡 **추가 설명**: FastAPI는 위에서부터 차례로 주소를 맞춰 봐요. `{post_id}`가 먼저 있으면 "search도 post_id겠지" 하고 가져가 버려요.

### Query Parameter (쿼리 매개변수)
**URL 뒤에 `?key=value` 형태로 붙는 값**이에요. 필터링, 정렬, 페이지네이션에 자주 써요. (예: `/search?q=fastapi&limit=10`)

```python
@app.get("/search")
def search(
    q: str = Query(..., min_length=2, max_length=30),   # 필수 (기본값 없음)
    limit: int = Query(10, ge=1, le=100),               # 선택 (기본값 10)
):
    return {"q": q, "limit": limit}
```

- `min_length`, `max_length`: 문자열 길이 제한 / `ge`, `le`: 숫자 범위 제한

**Path vs Query 구분법**: 리소스 식별은 Path, 옵션은 Query → **URL 경로에 있으면 Path, 없으면 Query**

```python
@app.get("/users/{user_id}/posts")      # /users/3/posts?limit=5
def list_posts(user_id: int, limit: int = 10):
    return {"user_id": user_id, "limit": limit}
```

### 타입 힌트(Type Hints)
**변수·함수·데이터의 의도된 타입을 코드로 적는 문법**이에요.
- 코드가 읽기 쉬워지고, IDE 자동완성과 오류 사전 탐지가 돼요.
- **실행 자체에는 영향이 없어요** (순수 Python 문법).
- 하지만 Pydantic, FastAPI가 이걸 **검증 규칙**으로 써요. FastAPI의 핵심 동작이 타입 힌트 위에 설계되어 있어요.

```python
name: str = "apple"
score: int | float                       # | 는 or (여러 타입 허용)
names: list[str] = ["a", "b"]            # 리스트 내부 타입까지
scores: dict[str, int] = {"math": 90}    # 딕셔너리
point: tuple[int, int] = (1, 2)          # 튜플
users: list[dict[str, int | str]] = [{"id": 1, "name": "alex"}]   # 중첩

name: str | None = None                  # Optional: 값이 없을 수도 있음 (None 허용)

def add(a: int, b: int) -> int:          # 입력 타입, -> 반환 타입
    return a + b
```

### Request Body (요청 본문)
- Query/Path는 **URL 기반** 입력이에요.
- Request Body는 **JSON으로 데이터를 보낼 때** 써요.

### Pydantic
**데이터 검증 + 파싱을 담당하는 라이브러리**로, FastAPI의 핵심 구성 요소예요.
- `BaseModel`을 상속하고, **타입 힌트 = 검증 규칙**이 돼요.
- JSON ↔ Python 객체를 자동으로 변환해요.

```python
from pydantic import BaseModel, Field

class Item(BaseModel):
    name: str = Field(..., min_length=2)
    price: int = Field(..., ge=0)
    description: str | None = None     # 선택값 (안 보내도 OK)
    is_active: bool = True             # 기본값 지정

item = Item(name="apple", price=1000)
item.model_dump()          # → 딕셔너리로
item.model_dump_json()     # → JSON 문자열로
Item.model_validate({"name": "apple", "price": 1000})   # 딕셔너리 → 객체

Item(name="apple", price="cheap")   # ValidationError (price가 int 아님)
Item()                              # ValidationError: name, price가 missing (필수값을 안 줌)
```

- **인스턴스를 만드는 순간 값을 검사**해요. FastAPI가 바로 이 기능으로 요청 데이터를 검사해요.
- **중첩 모델**: JSON 구조 그대로 모델로 표현할 수 있어요.

```python
class User(BaseModel):
    id: int
    name: str

class Order(BaseModel):
    user: User        # 모델 안에 모델
    amount: int
```

### 객체와 객체 지향
- **객체(Object)**: 프로그램 안에 표현하고 싶은 대상
  - 사물: 상품, 장바구니, 사람 / 개념: 시간, 돈, 나이
- **객체 지향(Object Oriented)**: 객체를 중심으로 프로그램을 설계하는 방식
- `class Product:` → `p = Product()` : 클래스(설계도)로 인스턴스(실제 물건)를 만들어요.

### JSON 자동 변환
클라이언트는 파이썬을 모르기 때문에, 응답은 **JSON 형태**로 바뀌어 전달돼요.

| 파이썬 반환값 | JSON 결과 |
| --- | --- |
| `(1, 2, 3)` 튜플 | `[1, 2, 3]` |
| `{1, 2, 3}` 세트 | `[1, 2, 3]` |
| `None` | `null` |

---

## 3일차 · 데이터베이스와 ORM

### 왜 데이터베이스가 필요한가?
리스트 `posts`에 저장한 데이터는 **서버를 끄면 사라져요.** RAM은 컴퓨터가 켜져 있는 동안만 기억하는 단기 기억이기 때문이에요.

| 메모리(list) 기반의 한계 | 데이터베이스의 역할 |
| --- | --- |
| 서버 재시작 시 데이터 소멸 | **영속성**(Persistence): 꺼져도 남음 |
| 여러 사용자/서버에서 공유 불가 | **동시성**: 여러 요청이 함께 써도 OK |
| | **신뢰성**: 데이터가 안전하게 관리됨 |

### ORM (Object Relational Mapping)
**SQL을 직접 쓰지 않고 객체로 DB를 조작하는 기술**이에요. 데이터베이스를 쓸 때도 OOP 방식을 쓰겠다는 뜻이에요.

| Python | 데이터베이스 |
| --- | --- |
| `Post` 클래스 | `posts` 테이블 |
| `post.title` | `title` 컬럼 |

- **SQLAlchemy**: Python에서 가장 널리 쓰이는 ORM, FastAPI와 궁합이 좋아요. (`pip install SQLAlchemy`)

### SQLAlchemy 3요소

| 요소 | 역할 | 💡 비유 |
| --- | --- | --- |
| **Engine** | DB와 실제로 연결되는 객체 | 도서관으로 가는 길(연결) |
| **Session** | DB 작업 단위, 트랜잭션 관리 | 한 번 방문해서 하는 일 묶음 |
| **Model** | 테이블 정의 | 책장 설계도 |

```python
from sqlalchemy import create_engine, Integer, String
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped, mapped_column

DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL, echo=True)        # echo=True: 실행되는 SQL을 로그로 보여 줌

SessionFactory = sessionmaker(
    bind=engine, autocommit=False, autoflush=False, expire_on_commit=False
)

class Base(DeclarativeBase):     # 모든 ORM 모델의 부모 클래스
    pass

class Item(Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128))
    price: Mapped[int] = mapped_column(Integer)

Base.metadata.create_all(bind=engine)    # 모델 기준으로 테이블 생성
```

- `autoincrement=True`: id를 1, 2, 3… 자동으로 늘려 줘요. (메모리 버전의 `len(posts) + 1` 역할)

### 조회 결과 꺼내는 방법

```python
stmt = select(Item.id, Item.name, Item.price)
result = session.execute(stmt)

result.mappings().all()   # 딕셔너리처럼
result.all()              # 튜플로
result.scalars().all()    # 첫 번째 값(객체)만 모아서 → 주로 이걸 씀
```

- 한 개만 필요하면 `result.scalar()` 또는 `session.scalar(stmt)`를 써요. 없으면 `None`이 나와요.

---

## 4일차 · DB CRUD, BackgroundTasks

### SQLAlchemy 조회 ↔ SQL

```python
stmt = select(Post).where(Post.id == post_id)
```

```sql
SELECT posts.id, posts.title, posts.content, posts.created_at
FROM posts
WHERE posts.id = 1;
```

- `select`는 4개 컬럼을 조회하지만, `where`에서 `id` 하나로 걸렀기 때문에 결과는 **최대 1개, 최소 0개**예요.

### 세션 열고 닫기 → 의존성 주입으로
세션은 쓰고 나면 꼭 닫아야 해요. 매번 `try/finally`를 쓰는 대신, FastAPI가 **대신 만들고 닫아 주게** 해요.

```python
def get_session():
    session = SessionFactory()
    try:
        yield session          # 요청 처리 동안 세션을 빌려줌
    finally:
        session.close()        # 요청이 끝나면 자동으로 닫음

@app.get("/items")
def list_items(session: Session = Depends(get_session)):
    return session.scalars(select(Item)).all()
```

- **의존성 주입(Dependency Injection)**: 요청 처리에 필요한 공통 자원(DB 세션 등)을 **FastAPI가 대신 생성해 주는 구조**예요.

### 게시물 생성 (POST)

```python
class CreatePostRequest(BaseModel):
    title: str = Field(examples=["Python"])
    content: str = Field(examples=["Python 배우기"])

@app.post(
    "/posts",
    summary="새로운 게시물 생성 API",
    response_model=PostReponse,   # 응답 형식 검사
    status_code=201,              # 201 Created
)
def create_new_post_handler(
    body: CreatePostRequest,          # 요청 본문이 자동으로 CreatePostRequest 객체로 변환
    session = Depends(get_session),
):
    new_post = Post(title=body.title, content=body.content)
    session.add(new_post)
    session.commit()
    return new_post
```

### Response Model
**응답 스키마를 고정**하고, 값 검사와 **불필요한 필드 자동 제거**를 해 줘요.
- 누락된 값이 있으면 에러(Internal Server Error), 불필요한 값(예: `memo`, `category`)은 빼 줘요.
- 약속한 데이터 모양을 마음대로 바꾸면 클라이언트 코드가 깨지기 때문에, **검사하고 주는 게 안전해요.**

### HTTP 상태 코드
서버가 요청 처리 결과를 숫자로 표현한 거예요.

| 기능 | Method | 상태 코드 |
| --- | --- | --- |
| 생성 | POST | **201** |
| 전체 조회 / 단일 조회 | GET | 200 |
| 수정 | PUT / PATCH | 200 |
| 삭제 | DELETE | **204** |
| 자원 없음 | 모든 메서드 | **404** |
| 데이터 검증 실패 | 모든 메서드 | **422** |

### 에러 처리

```python
raise HTTPException(status_code=404, detail="존재하지 않는 게시물입니다.")
```
- 요청 처리 중 생긴 예외를 **의도한 형태의 HTTP 응답**으로 돌려줘요.

### BackgroundTasks
**응답을 먼저 보내고, 그 뒤에 실행되는 작업**이에요. 클라이언트는 결과를 기다리지 않아요.
- `return` 하면 함수가 끝나서 그 뒤 코드는 실행되지 않아요. 이메일 100통(1통 100ms → 10초)처럼 오래 걸리는 일을 뒤로 미룰 때 써요.

```python
def send_email(email_list):
    for email in email_list:
        time.sleep(3)
        print(f"{email}에게 새로운 이메일이 전송되었습니다.")

background_tasks.add_task(send_email, ["alex@example.com", "bob@example.com"])
```

| 써도 되는 작업 | 쓰면 안 되는 작업 |
| --- | --- |
| 이메일·알림 전송, 간단한 후처리처럼 **실패해도 괜찮은 일** | 정산, 결제처럼 **돈과 관련된 중요한 일** |

- ❌ 너무 오래 걸리는 작업은 **서버 전체 성능**에 영향을 줄 수 있어요.

> 💡 **추가 설명**: BackgroundTasks는 서버가 꺼지거나 에러가 나면 작업이 그냥 사라질 수 있어요. 그래서 반드시 성공해야 하는 일에는 맞지 않아요.

---

## 5일차 · 비동기 프로그래밍 ①

### 동기 vs 비동기

| 구분 | 동기 (Synchronous) | 비동기 (Asynchronous) |
| --- | --- | --- |
| 뜻 | 호출한 쪽이 끝날 때까지 **기다림** | 기다리는 동안 **다른 작업 수행** |
| 순서 | 앞 작업이 끝나야 다음 작업 시작 | 동시에 여러 개 처리하는 것처럼 보임 |
| 🍜 비유 | 라면 끓이는 동안 가만히 서 있기 | 물 끓이는 동안 설거지, 테이블 정리 |

```text
동기    요청A [처리][ 대기... ][처리]
        요청B                        [처리][ 대기... ][처리]   → 오래 걸림

비동기  요청A [처리][ 대기... ][처리]
        요청B      [처리][ 대기... ][처리]                   → 대기 시간이 겹쳐서 빨라짐
```

- **동기의 문제점**: 기다리는 동안 아무것도 못 해서 자원이 낭비돼요. 특히 **I/O 작업**에 비효율적이에요. (단, 동기가 항상 나쁜 건 아니에요.)
- **I/O 작업**: CPU 계산이 아니라 **외부와 데이터를 주고받는 작업** (네트워크, 파일, DB)
- **비동기가 필요한 상황**: 여러 사용자가 동시에 쓰는 웹 서버. DB·외부 API·파일 대기가 자주 생기니, 그 시간에 다른 요청을 처리해야 해요. (음식이 조리되는 동안 다른 주문 받기)

### asyncio와 코루틴
- **asyncio**: Python에서 비동기 프로그래밍을 지원하는 공식 라이브러리
- **코루틴(coroutine)**: **중간에 멈췄다가 다시 이어서 실행할 수 있는 함수**
  - co(함께) + routine(함수) → **서로 협력하며 실행되는 함수**. "너 한 번, 나 한 번" 양보하면서 실행돼요.

```python
import asyncio

async def hello():       # async def로 정의 → 코루틴 함수
    print("hello")

coro = hello()           # 호출하면 실행되지 않고 → 코루틴 객체 생성
asyncio.run(coro)        # 실제 실행
```

### await
**"여기서 잠깐 멈추고, 다른 코루틴에게 실행을 넘겨라"**라는 키워드예요.
- 언제 기다리게 될지는 실행 전까지 코루틴이 스스로 알 수 없어요. 그래서 **개발자가 `await`로 표시**해 줘요.

```python
async def a():
    print("A: 시작")          # ① 
    await asyncio.sleep(2)    # ② 여기서 양보 (2초 대기)
    print("A: 끝")            # ⑤

async def b():
    print("B: 시작")          # ③
    await asyncio.sleep(1)    # ④ 여기서 양보 (1초 대기)
    print("B: 끝")            # ⑥ ← B가 먼저 깨어나서 먼저 끝남

async def main():
    await asyncio.gather(a(), b())   # 여러 코루틴을 함께 실행

asyncio.run(main())
```

> 💡 **추가 설명**: 동기였다면 A(2초) + B(1초) = 3초가 걸려요. 코루틴은 대기가 겹쳐서 약 2초면 끝나요.

### ⭐ asyncio 핵심 요약
1. **여러 코루틴을 번갈아 실행**해서, 동시에 여러 작업이 처리되는 것처럼 느끼게 해요(멀티태스킹).
2. 코루틴은 **`await`를 만났을 때만** 실행을 양보해요. 어디서 양보할지는 개발자가 정해요.
3. 그러니 **`await`를 언제, 어디에 붙일지**만 알면 돼요.

### ⭐ `await`를 쓰는 두 가지 조건

| 조건 | ✅ 맞는 예 | ❌ 틀린 예 |
| --- | --- | --- |
| 1. **`async def` 함수 안**에서만 | `async def main(): await hello()` | 함수 밖에서 `await coro` |
| 2. **기다려야 하는 작업(awaitable)**일 때 | `await asyncio.sleep(3)` | `await time.sleep(3)` → 에러 |

**awaitable인지 판단하는 법**
1. `async def`로 정의된 함수인가? → 코루틴 객체를 반환하므로 await 가능
2. 비동기 라이브러리 함수인가? (asyncio, aiohttp, asyncpg, aiofiles 등) → 대부분 awaitable
3. I/O 대기가 생기는 작업인가? (네트워크, DB, 파일, sleep) → 비동기 버전이면 awaitable일 가능성 높음

### FastAPI와 비동기
- FastAPI는 **비동기 기반** 프레임워크예요. 여러 코루틴을 번갈아 실행해서 동시에 많은 요청을 처리해요.
- 그런데 지금까지 `def`(동기)로만 썼는데도 괜찮았던 이유:
  - **동기 함수(`def`)는 이벤트 루프가 아니라 스레드 풀에서 따로 실행**되고, 결과만 이벤트 루프로 돌아와요. 그래서 메인 이벤트 루프가 막히지 않아요. (`fastapi/routing.py`의 `run_endpoint_function`)

| 용어 | 뜻 |
| --- | --- |
| 스레드 풀(Thread Pool) | 미리 만들어 둔 작업자(스레드)들의 모음. 이벤트 루프를 막지 않으려고 동기 작업을 대신 처리 |
| 기본 개수 | **40개** |
| 너무 적으면 | 요청이 밀림 |
| 너무 많으면 | 메모리 사용과 컨텍스트 스위칭 비용 증가 |

- 동기 코드를 많이 쓴다면 **스레드 풀 크기 = 동시 처리량**이에요.

---

## 6일차 · 비동기 ②, CRUD 완성, 모델 준비

### 이벤트 루프(Event Loop)
**누가 언제 실행될지 판단하고 순서를 조정하는 관리자**예요.
- 코루틴이 `await`에서 양보하면 → 실행 가능한 다른 코루틴을 골라 실행 → 대기가 끝난 코루틴을 다시 깨워 이어서 실행해요.
- 🍼 **세 쌍둥이 밥 먹이기**: 한 아이에게 한 숟갈 먹이고, 그 아이가 씹는 동안(`await`) 다른 아이를 먹여요. 부모는 쉬지 않고 일하고, 아이들은 동시에 먹는 것처럼 보여요. (**부모 = 이벤트 루프, 아이 = 코루틴**)
- **`await` = 실행권 반납**

```mermaid
flowchart LR
    EL((이벤트 루프)) -->|실행| A[코루틴 A]
    A -->|await: 반납| EL
    EL -->|실행| B[코루틴 B]
    B -->|await: 반납| EL
```

### ❗ 이벤트 루프를 블로킹하면 안 돼요
- **블로킹(Blocking)**: 오래 걸리는 작업이 실행 흐름을 붙잡고 제어권을 넘기지 않는 것
- 이벤트 루프가 멈추면 **모든 비동기 작업이 함께 멈춰요.**

### FastAPI 비동기 주의사항 3가지

| 상황 | 할 일 |
| --- | --- |
| 1. **동기(`def`)** 로 쓸 거면 | 스레드 풀 개수 조절 (기본 40개) |
| 2. **비동기(`async def`)** 로 쓸 거면 | 이벤트 루프 블로킹 주의, I/O 대기는 반드시 `await` |
| 3. 비동기 안에서 **동기 함수를 꼭 써야** 하면 | `await run_in_threadpool(sync_function)`으로 스레드에 넘기기 |

**스레드 풀 크기 조절 – lifespan 사용**

```python
@asynccontextmanager
async def lifespan(_):
    # 서버가 시작하자마자 할 일
    limiter = anyio.to_thread.current_default_thread_limiter()
    limiter.total_tokens = 200        # 스레드 풀 40 → 200
    yield
    # 서버가 종료되기 직전에 할 일

app = FastAPI(title="My Blog", lifespan=lifespan)
```

**비동기 ORM 전환** (`pip install aiosqlite greenlet`)

```python
DATABASE_URL = "sqlite+aiosqlite:///./test.db"
async_engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionFactory = sessionmaker(bind=async_engine, class_=AsyncSession, ...)

async def get_async_session():
    session = AsyncSessionFactory()
    try:
        yield session
    finally:
        await session.close()

# I/O가 발생하는 시점에만 await
result = await session.execute(select(User))
users = result.scalars().all()     # 결과 꺼내기는 I/O 아님 → await 없음
session.add(new_user)              # 메모리에 담기만 함 → await 없음
await session.commit()             # DB에 실제로 저장 → await
```

> ⭐ **비동기는 단일 요청을 빠르게 하는 게 아니에요.** 대기 시간을 효율적으로 써서 **전체 처리량(Throughput)**을 늘리는 방식이에요.

### CRUD 정리

| 기능 | 메서드 | 경로 | 상태 코드 | 핵심 |
| --- | --- | --- | --- | --- |
| 전체 조회 | GET | `/posts` | 200 | `response_model=list[PostReponse]` |
| 검색 | GET | `/posts/search?q=python` | 200 | `Query(min_length=2)`, `or_` + `contains` |
| 상세 조회 | GET | `/posts/{post_id}` | 200 / 404 | 없으면 `HTTPException(404)` |
| 생성 | POST | `/posts` | 201 | 요청 본문을 클래스로 검사 |
| 수정 | PATCH | `/posts/{post_id}` | 200 / 404 | 보낸 값만 바꿈 |
| 삭제 | DELETE | `/posts/{post_id}` | 204 / 404 | `session.delete` 후 `commit` |

```python
# 검색: 제목 또는 내용에 q가 들어 있으면
stmt = select(Post).where(
    or_(
        Post.title.contains(q),
        Post.content.contains(q),
    )
)
```

### PATCH: 선택적(Optional) 값

```python
class UpdatePostRequest(BaseModel):
    title: str | None = None     # 안 보내도 OK → 기본값 None
    content: str | None = None

@app.patch("/posts/{post_id}", response_model=PostReponse)
def update_post_handler(
    post_id: int = Path(ge=1),
    body: UpdatePostRequest = Body(),
    session = Depends(get_session),
):
    post = session.execute(select(Post).where(Post.id == post_id)).scalar()
    if post is None:
        raise HTTPException(status_code=404, detail="존재하지 않는 게시물입니다.")
    if body.title is not None:
        post.title = body.title
    if body.content is not None:      # if-if : 둘 다 각각 확인
        post.content = body.content
    session.commit()
    return post
```

| 구조 | 동작 | 이 코드에 쓰면 |
| --- | --- | --- |
| `if` – `if` | 이것도 확인하고, 저것도 확인 | ✅ 둘 다 수정 가능 |
| `if` – `elif` | 이것이 아니면 저것을 확인 | ❌ title이 수정되면 content는 건너뜀 |

> 💡 **추가 설명** (기본값을 `"default"`로 채우면 뭐가 문제일까?): 기본값을 `None`으로 두면 "안 보냄"을 구분할 수 있어요. `"default"`로 채우면 사용자가 제목을 안 보냈을 때도 제목이 `"default"`로 **덮어써져 버려요.**

### 실습 모델 준비 (ML 모델 서빙 시작)

**Llama 3.2 1B Instruct**
- **LLaMA**(Large Language Model Meta AI): Meta가 공개한 대형 언어 모델
- 약 1B(10억) 파라미터의 **경량** 모델, 지시·질의응답·대화에 최적화, **CPU에서도** 실습 가능
- 보통 **양자화(GGUF)** 형태로 써요.
  - **양자화**: 모델의 숫자 정밀도를 낮춰서 **메모리 사용량과 연산량을 줄이는** 기법

> 💡 **추가 설명**: 양자화는 고화질 사진을 살짝 압축하는 것과 비슷해요. 화질(정확도)은 조금 떨어지지만 용량이 확 줄어서 내 노트북에서도 돌릴 수 있어요. 파일명의 `Q4`가 4비트로 줄였다는 뜻이에요.

**Hugging Face**: AI 모델을 공유·배포·실행할 수 있는 중앙 플랫폼

```bash
pip install huggingface_hub
hf auth login          # Read 토큰 발급 필요 (일부 LLaMA 모델은 라이선스 동의 필요)
hf download bartowski/Llama-3.2-1B-Instruct-GGUF Llama-3.2-1B-Instruct-Q4_K_M.gguf --local-dir ./models
```

---

## 7일차 · 로컬 LLM 추론과 스트리밍

### llama.cpp
**LLaMA 계열 모델을 C/C++로 구현한 경량 추론 엔진**이고, Python에서는 `llama-cpp-python`으로 써요.

```bash
pip install llama-cpp-python
# 설치 실패 시 C++ 컴파일러 설치
# Mac: xcode-select --install
# Windows: Visual Studio Build Tools 설치
```

### LLM 기본 구조
- LLM은 본질적으로 **다음 토큰을 예측하는 확률 모델**이에요.
- **프롬프트**: 모델이 다음 토큰을 예측하도록 넣어 주는 텍스트 컨텍스트

| 역할(role) | 누가 쓰나 | 내용 |
| --- | --- | --- |
| system | 관리자 | 모델의 성격, 규칙, 행동 방식 (최상위 지시문) |
| user | 사용자 | 실제 질문, 요청 |
| assistant | AI | 이전에 모델이 생성했던 답변 |

### 모델 로드와 추론

```python
from llama_cpp import Llama

llm = Llama(
    model_path="./models/Llama-3.2-1B-Instruct-Q4_K_M.gguf",   # 모델 경로
    n_ctx=4096,            # 컨텍스트 크기 (기억할 수 있는 토큰 수)
    n_threads=2,           # CPU에서 몇 개의 스레드로 계산할지
    verbose=False,         # 로그 출력을 간단하게
    chat_format="llama-3", # 응답 생성 포맷
)

SYSTEM_PROMPT = (
    "You are a concise assistant. "
    "Always reply in the same language as the user's input. "
    "Do not change the language. "
    "Do not mix languages."
)

response = llm.create_chat_completion(
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ],
    max_tokens=256,
    temperature=0.7,
)
answer = response["choices"][0]["message"]["content"]
```

- 만든 `llama.py`를 사용자에게 배포하려면 → **FastAPI로 API 서버**를 만들어요.

### temperature
답변을 얼마나 **보수적/창의적**으로 만들지 정하는 값이에요.

| 값 | 체감 |
| --- | --- |
| 0.0 ~ 0.2 | 거의 결정적, 같은 질문에 같은 답 |
| 0.3 ~ 0.6 | 안정적 + 약간의 자연스러움 |
| 0.7 ~ 0.9 | 다양함 증가, 표현 풍부 |
| 1.0+ | 창의적이지만 헛소리 위험 |

### 상식으로 알고 있기 (깊게 X)
- **HBM(High Bandwidth Memory, 고대역폭 메모리)**: 한 번에 주고받는 데이터 양이 아주 큰 메모리. AI 연산에 중요해요.

### 스트리밍(Streaming) vs 배치(Batch)

| 방식 | 동작 | 예 |
| --- | --- | --- |
| 배치 | 전부 준비 → **한 번에** 전달 | 파일 다 읽고 한 번에 응답 |
| 스트리밍 | 준비되는 즉시 → **조각(chunk) 단위**로 전달 | 유튜브, ChatGPT 답변 |

- 스트리밍을 쓰는 이유: ① 끝까지 안 보는 경우가 있어서 낭비를 줄이고 ② 다 받을 때까지 기다리지 않고 바로 보여 줄 수 있어서

### 제너레이터(Generator)
**값을 한 번에 하나씩 만들어 주는 이터레이터**예요. 모든 값을 미리 메모리에 올리지 않고 필요할 때마다 계산해요.

| 특징 | 설명 |
| --- | --- |
| `yield` | return처럼 값을 주지만, **함수 상태를 유지한 채 멈춤** → 다음 호출 때 이어서 실행 |
| 지연 계산 (lazy evaluation) | 값을 미리 다 만들지 않고 요청될 때 생성 → 메모리 효율적 |
| `next()` | 값을 하나씩 꺼냄 (for문도 내부적으로 이걸 씀) |

```python
def count_up_to(n):
    i = 1
    while i <= n:
        yield i
        i += 1

gen = count_up_to(3)    # 괄호를 붙여 호출해야 제너레이터 객체가 됨
print(next(gen))        # 1
print(next(gen))        # 2

for x in count_up_to(5):
    print(x)
```

**왜 쓰나?**
1. **메모리 절약**: 리스트는 결과를 전부 메모리에 올리지만, 제너레이터는 하나씩 만들어 바로 소비해요. (100만 개 리스트 vs 제너레이터를 `sys.getsizeof`로 비교하면 차이가 엄청나요.)
2. **지연 시간 개선**: 먼저 나온 것부터 바로 처리해요.

### 스트리밍 테스트 (curl)

```bash
# Mac
curl -N -X POST http://127.0.0.1:8000/chats -H "Content-Type: application/json" -d '{"user_prompt": "Python이 뭐야?"}'

# Windows
curl.exe -N -X POST "http://127.0.0.1:8000/chats" -H "Content-Type: application/json" -d "{\"user_prompt\":\"Python이 뭐야?\"}"
```
- `-N`: 논 버퍼링(no buffer). 받는 즉시 화면에 출력

### AI에게 잘 요청하는 법
- 컨텍스트(토큰)를 아끼려면 **"이거 해줘"보다 상황 설명**을 잘 해야 해요.
- "안 돼, 다시 해"는 금물 ❌ → **"이렇게 했더니 이런 결과가 나와서 안 된다"**고 설명해야 해요.

---

## 8일차 · LLM 서버, 컨텍스트, OpenAI API

### LLM에게 기억이란 없어요
- LLM은 이전 대화를 기억하지 못해요. **이전 대화를 매번 같이 보내서(컨텍스트 주입)** 기억하는 것처럼 보이게 해요.
- **메모리**: 컨텍스트와는 별개로, 대화에서 중요한 정보를 골라 저장해 두는 것. 모든 대화에 영향을 주는 "나에 대한 전반적인 정보"예요.

```mermaid
flowchart LR
    U[새 질문] --> C[context 리스트<br/>system + 지난 대화 + 새 질문]
    C --> L[LLM]
    L --> R[답변]
    R -->|context에 추가| C
```

### LLM 추론 서버 (main.py)

```python
@asynccontextmanager
async def lifespan(app):
    app.state.llm = Llama(...)   # 서버 시작 시 모델을 한 번만 불러 둠
    yield

app = FastAPI(title="LLM 추론 API", lifespan=lifespan)

context = [{"role": "system", "content": SYSTEM_PROMPT}]

def get_llm(request: Request):   # 의존성 주입용 함수
    return request.app.state.llm

@app.post("/chats", summary="LLM 채팅 API")
def create_chat_handler(
    user_prompt: str = Body(embed=True),
    llm = Depends(get_llm),
):
    context.append({"role": "user", "content": user_prompt})

    def token_generator():                   # 함수 안에 함수 정의 가능
        response = llm.create_chat_completion(
            messages=context, max_tokens=256, temperature=0.7,
            stream=True,                     # 응답을 토큰 단위로 받기
        )
        assistant_prompt = ""
        for chunk in response:
            token = chunk["choices"][0]["delta"].get("content")
            if token:
                assistant_prompt += token    # AI가 말한 내용을 토큰 단위로 기록
                yield token
        # 답변이 다 끝난 뒤 한 번만 기록
        context.append({"role": "assistant", "content": assistant_prompt})

    return StreamingResponse(
        token_generator(),                   # 제너레이터 "객체" (괄호 필수)
        media_type="text/event-stream",
    )
```

| 개념 | 설명 |
| --- | --- |
| `lifespan` | 🍲 국밥집이 오픈 전에 육수를 끓이듯, 서버도 시작 전에 무거운 모델을 미리 준비 |
| `app.state` | 서버 안에서 값을 공유하는 저장소(공유 폴더) |
| `Depends` | "이 함수가 필요해(의존해)". 필요한 값을 FastAPI가 대신 넣어 줌(의존성 주입) |
| `Body(embed=True)` | 값을 `{"user_prompt": "..."}`처럼 **키로 감싼** JSON으로 받음 (embed = 끼워넣다). 값이 하나뿐이라 클래스를 따로 안 만들어도 됨 |
| `StreamingResponse` | 서버가 데이터를 만드는 즉시 조금씩 클라이언트에 전송. 제너레이터에서 `next()`로 하나씩 꺼냄 |

### OpenAI API 활용
OpenAI의 ChatGPT를 **API 형태로 호출**해서 써요.
- FastAPI 서버 → OpenAI 서버로 요청. **우리가 직접 모델을 돌릴 필요가 없어요.**
- **API Key**가 필요해요. 나를 식별하는 비밀번호 같은 것이라 **절대 공개 금지, GitHub에 올리면 안 돼요.**

```bash
pip install openai pydantic-settings
```

**API Key 관리 (`.env` + pydantic-settings)**

```text
# .env  (반드시 .gitignore에 .env 추가)
OPENAI_API_KEY=sk-xxxx
```

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str          # .env의 OPENAI_API_KEY를 자동으로 읽음
    class Config:
        env_file = ".env"

settings = Settings()
```

**기본 호출 (동기 / 비동기)**

```python
from openai import OpenAI, AsyncOpenAI

client = OpenAI(api_key=settings.openai_api_key)
resp = client.responses.create(model="gpt-4.1-mini", input=user_input)
resp.output_text            # 답변 글자

async_client = AsyncOpenAI(api_key=settings.openai_api_key)
resp = await async_client.responses.create(...)   # async def 안에서 await
```

**응답 스키마 고정 (구조화된 출력)**

```python
class OpenAIResponse(BaseModel):
    result: str = Field(description="최종 답변")
    confidence: float = Field(description="0~1 사이의 신뢰도")

response = client.responses.parse(
    model="gpt-4.1-mini", input=user_input,
    text_format=OpenAIResponse,       # 이 모양대로 답하게 함
)
response.output_parsed                # OpenAIResponse 객체로 받음
```

**OpenAI 스트리밍**

```python
client = AsyncOpenAI(api_key=settings.openai_api_key)

@app.post("/chat-gpt", summary="ChatGPT API")
async def call_chat_gpt(user_prompt: str = Body(embed=True)):
    async def event_generator():
        async with client.responses.stream(
            model="gpt-4.1-mini",
            input=[
                {"role": "system", "content": "한 줄로 짧게 답변"},
                {"role": "user", "content": user_prompt},
            ],
        ) as stream:
            async for event in stream:
                if event.type == "response.output_text.delta":
                    yield event.delta          # 토큰만 꺼내서 보냄
                elif event.type == "response.completed":
                    break

    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

> 💡 **추가 설명**: 스트리밍에 `text_format`(구조화된 출력)을 같이 쓰면, 글자 대신 `{"result": ...` 같은 **JSON 조각**이 흘러나와요. 일반 글자로 흘려보내고 싶으면 `text_format`을 빼면 돼요.

### 로컬 LLM vs OpenAI API: 왜 하나는 `def`, 하나는 `async def`?

| 구분 | 로컬 LLM (llama-cpp) | OpenAI API |
| --- | --- | --- |
| 일하는 곳 | **내 컴퓨터 CPU**가 직접 계산 | **OpenAI 서버**가 계산, 나는 기다림 |
| 작업 종류 | CPU Bound | I/O Bound (네트워크 대기) |
| 알맞은 방식 | 동기 `def` (스레드 풀에서 실행) | 비동기 `async def` + `await` |

> 💡 **추가 설명**: 비동기는 **기다리는 시간**을 아껴 주는 기술이라 I/O Bound에 효과가 있어요. CPU가 쉬지 않고 계산하는 작업은 기다리는 시간이 없어서 비동기의 이점이 없고, `async def` 안에서 돌리면 오히려 이벤트 루프를 막아요. 그래서 CPU 작업은 동기 `def`가 최선이에요.

### 실습에서 만난 에러 (복습용)

| 에러 | 원인 | 해결 |
| --- | --- | --- |
| `TypeError: 'function' object is not iterable` | `StreamingResponse(event_generator)` 괄호 없음 | `event_generator()`처럼 **호출해서** 넘기기 |
| `401 Your API key has been invalidated` | 무효화된(바뀐) API 키 사용 | 새 키를 `.env`에 넣고 서버 재시작 |
| `404 Not Found` | 요청 경로 오타 (`/chat-chat`) | 코드의 경로(`/chat-gpt`)와 맞추기 |

---

## 🤔 헷갈리기 쉬운 개념 한 번에 정리

| 헷갈리는 것 | 차이 |
| --- | --- |
| **클래스 vs 인스턴스** | 클래스 = 설계도(`class Post`), 인스턴스 = 설계도로 만든 실제 물건(`Post(...)`) |
| **고정 경로 vs 변수 경로** | `/posts/search`는 정확히 일치, `/posts/{post_id}`는 아무 값이나 받음 → **고정 경로 먼저** |
| **Path vs Query vs Body** | Path: URL 경로 안(`/posts/1`, 리소스 식별) / Query: 물음표 뒤(`?q=python`, 옵션) / Body: 요청 본문 JSON |
| **`ge` / `gt` / `le` / `lt`** | e(equal)가 붙으면 "같음 포함" → ge 이상, gt 초과, le 이하, lt 미만 |
| **404 vs 422** | 404: 찾는 자원이 없음 / 422: 보낸 데이터가 검증에 실패함 (타입·형식 오류) |
| **201 vs 204** | 201: 생성 성공 / 204: 성공했지만 돌려줄 내용 없음 (삭제) |
| **PUT vs PATCH** | 💡 PUT은 전체 교체, PATCH는 **보낸 부분만** 수정 (수업은 PATCH 사용) |
| **`if-if` vs `if-elif`** | if-if는 둘 다 검사, if-elif는 앞이 맞으면 뒤를 건너뜀 |
| **RAM vs 데이터베이스** | RAM은 서버 끄면 사라짐, DB는 영구 저장(영속성) |
| **Engine vs Session vs Model** | Engine: DB 연결 / Session: 작업 단위 / Model: 테이블 정의 |
| **동기 vs 비동기** | 동기: 끝날 때까지 기다림 / 비동기: 기다리는 동안 다른 일 |
| **`time.sleep` vs `asyncio.sleep`** | `time.sleep`은 블로킹(await 불가), `asyncio.sleep`은 양보(await 가능) |
| **`def` vs `async def` (FastAPI)** | `def`는 스레드 풀에서 실행, `async def`는 이벤트 루프에서 실행 → `async def` 안에서 오래 걸리는 동기 작업 금지 |
| **비동기 = 빨라짐?** | ❌ 단일 요청 속도는 그대로, **전체 처리량**이 늘어남 |
| **`return` vs `yield`** | return은 값 주고 **끝**, yield는 값 주고 **일시정지** 후 이어서 |
| **`func` vs `func()`** | `func`는 함수 그 자체, `func()`는 호출 결과(제너레이터·코루틴 객체 등) |
| **스트리밍 vs 배치** | 조금씩 바로 보냄 vs 다 만들고 한 번에 보냄 |
| **컨텍스트 vs 메모리** | 컨텍스트 = 이번 대화 내용을 매번 같이 보냄 / 메모리 = 모든 대화에 쓰이는 나에 대한 정보 |
| **CPU Bound vs I/O Bound** | CPU가 계속 계산(로컬 LLM) → 동기 / 네트워크·DB 대기(OpenAI) → 비동기 |
| **BackgroundTasks에 맞는 일** | 실패해도 되는 일(알림)만 ⭕, 돈 관련 일 ❌ |

---

## 📖 용어 총정리

| 용어 | 발음 | 뜻 |
| --- | --- | --- |
| API | 에이피아이 | 프로그램끼리 요청·응답을 주고받는 약속된 창구 |
| Framework | 프레임워크 | 개발에 필요한 뼈대와 도구를 갖춘 틀 |
| Library | 라이브러리 | 가져다 쓰는 코드 뭉치 |
| Virtual Environment (venv) | 버추얼 인바이런먼트 (브이엔브이) | 프로젝트별로 라이브러리를 분리하는 공간 |
| Activate / Deactivate | 액티베이트 / 디액티베이트 | 가상환경 켜기 / 끄기 |
| Class / Instance | 클래스 / 인스턴스 | 설계도 / 설계도로 만든 실제 객체 |
| Object Oriented (OOP) | 오브젝트 오리엔티드 | 객체 중심으로 설계하는 방식 |
| Routing | 라우팅 | 요청 주소에 맞는 함수 찾기(길 찾기) |
| Decorator | 데코레이터 | 함수를 감싸 전/후에 공통 기능을 붙이는 문법 (`@`) |
| Endpoint | 엔드포인트 | 요청을 받는 API 주소 하나하나 |
| Swagger | 스웨거 | 자동 생성되는 API 문서·테스트 화면 (`/docs`) |
| Type Hint | 타입 힌트 | 변수의 타입을 알려 주는 표시 |
| Optional | 옵셔널 | 값이 없어도 되는 것 (`None`을 허용하는 타입) |
| Validation | 밸리데이션 | 값이 올바른지 검사 |
| Pydantic / BaseModel | 파이댄틱 / 베이스모델 | 데이터 검증·파싱 라이브러리 / 그 기본 클래스 |
| Path Parameter | 패스 파라미터 | URL 경로 안에 들어가는 값 |
| Query Parameter | 쿼리 파라미터 | `?key=value`로 붙는 값 |
| Request Body | 리퀘스트 바디 | 요청 본문 (JSON) |
| Response Model | 리스폰스 모델 | 응답 형식을 고정하고 검사하는 클래스 |
| Status Code | 스테이터스 코드 | 응답 상태 번호 (200, 201, 204, 404, 422) |
| JSON | 제이슨 | 클라이언트와 주고받는 데이터 형식 |
| Persistence | 퍼시스턴스 | 영속성. 프로그램이 꺼져도 데이터가 남는 것 |
| ORM | 오알엠 | DB 데이터를 객체로 다루는 기술 (Object Relational Mapping) |
| SQLAlchemy | 에스큐엘 알케미 | Python 대표 ORM 라이브러리 |
| Engine / Session / Commit | 엔진 / 세션 / 커밋 | DB 연결 / 작업 단위 / 변경 내용 확정 |
| Dependency Injection (Depends) | 디펜던시 인젝션 (디펜즈) | 필요한 자원을 FastAPI가 대신 만들어 넣어 주는 것 |
| BackgroundTasks | 백그라운드 태스크스 | 응답 후 뒤에서 실행하는 작업 |
| Synchronous / Asynchronous | 싱크로너스 / 에이싱크로너스 | 동기 / 비동기 |
| I/O | 아이오 | 입출력. 외부(네트워크·파일·DB)와 데이터를 주고받는 작업 |
| asyncio | 에이싱크 아이오 | Python 공식 비동기 라이브러리 |
| Coroutine | 코루틴 | 멈췄다 이어서 실행할 수 있는, 협력하는 함수 |
| await / Awaitable | 어웨잇 / 어웨이터블 | 실행권 양보 / 기다릴 수 있는 대상 |
| gather | 개더 | 여러 코루틴을 함께 실행 |
| Event Loop | 이벤트 루프 | 코루틴 실행 순서를 관리하는 관리자 |
| Blocking | 블로킹 | 실행 흐름을 붙잡고 제어권을 넘기지 않는 것 |
| Thread Pool | 스레드 풀 | 동기 작업을 대신 처리하는 작업자 모음 (기본 40개) |
| Throughput | 스루풋 | 일정 시간 동안의 전체 처리량 |
| Lifespan | 라이프스팬 | 서버 시작·종료 시점에 할 일 |
| State | 스테이트 | `app.state`, 서버 내부 공유 저장소 |
| LLM | 엘엘엠 | 대규모 언어 모델 (Large Language Model) |
| LLaMA | 라마 | Meta가 공개한 LLM |
| Quantization | 퀀타이제이션 | 양자화. 숫자 정밀도를 낮춰 모델을 가볍게 만드는 기법 |
| GGUF | 지지유에프 | llama.cpp에서 쓰는 양자화 모델 파일 형식 |
| Hugging Face | 허깅 페이스 | AI 모델 공유·배포 플랫폼 |
| Inference | 인퍼런스 | 추론. 모델로 답을 만드는 것 |
| Token | 토큰 | AI가 글을 처리하는 조각 단위 |
| Context | 컨텍스트 | AI에게 함께 보내는 대화 내용 |
| Prompt (System / User / Assistant) | 프롬프트 (시스템 / 유저 / 어시스턴트) | AI에게 주는 지시·질문 / 역할별 메시지 |
| Temperature | 템퍼러처 | 답변의 창의성 정도 (낮으면 일관, 높으면 다양) |
| HBM | 에이치비엠 | 고대역폭 메모리 (상식 수준) |
| Streaming / Batch | 스트리밍 / 배치 | 조각으로 바로 보내기 / 한 번에 보내기 |
| Chunk | 청크 | 스트리밍으로 보내는 데이터 조각 |
| Generator / yield | 제너레이터 / 일드 | 값을 하나씩 만들어 주는 함수 / 값 주고 일시정지 |
| Lazy Evaluation | 레이지 이밸류에이션 | 지연 계산. 필요할 때만 값을 만드는 것 |
| CPU Bound / I/O Bound | 씨피유 바운드 / 아이오 바운드 | 계산이 오래 걸리는 작업 / 대기가 오래 걸리는 작업 |
| API Key | 에이피아이 키 | 외부 API를 쓸 수 있는 비밀 열쇠 (`.env`에 보관) |

---

## ✅ 최종 정리: 꼭 기억할 핵심

1. **새 프로젝트 = 가상환경부터** (`python -m venv .venv` → 활성화 → `pip install "fastapi[standard]"`)
2. **고정 경로는 변수 경로보다 먼저** 선언한다. 경로에 있으면 Path, 없으면 Query.
3. **타입 힌트 = 검증 규칙.** Pydantic 클래스로 요청(Body)과 응답(`response_model`)을 검사한다.
4. **RAM은 휘발성**, 영구 저장은 DB. SQLAlchemy는 **Engine(연결) · Session(작업) · Model(테이블)**.
5. **세션은 `Depends(get_session)`으로** FastAPI가 열고 닫게 한다.
6. **BackgroundTasks는 실패해도 되는 일**에만 쓴다.
7. **`await`는 `async def` 안에서, 기다리는 작업에만.** 이벤트 루프를 블로킹하지 않는다.
8. **비동기는 개별 요청이 아니라 전체 처리량을 늘린다.** CPU 작업(로컬 LLM)은 `def`, I/O 작업(OpenAI API)은 `async def`.
9. **스트리밍 = 제너레이터 + `yield` + `StreamingResponse(함수())`** (괄호 꼭!)
10. **LLM은 기억이 없다** → context를 매번 같이 보낸다. **API 키는 `.env`에, `.env`는 `.gitignore`에.**
