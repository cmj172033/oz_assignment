# main을 중점으로 두고 웹서버가 동작함
import anyio
from contextlib import asynccontextmanager

import time
from datetime import datetime

from fastapi import FastAPI, Path, Query, Body, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field

from sqlalchemy import select, or_

from connection import get_session
from connection_async import get_async_session
from model import Post

posts = [
    {"id": 1, "title": "첫 번째 게시물", "content": "안녕하세요."},
    {"id": 2, "title": "두 번째 게시물", "content": "잘 부탁드립니다."},
]

# 게시물 응답 데이터 형식
class PostReponse(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime

@asynccontextmanager
async def lifespan(_):
    # 서버가 시작하자마자 해야될 작업
    limiter = anyio.to_thread.current_default_thread_limiter()
    limiter.total_tokens = 200
    yield 
    # 서버가 종료되기 직전에 해야될 작업

app = FastAPI(title="My Blog", lifespan=lifespan)               # 수명, 생애주기 

@app.get(
    "/posts",
    summary="전체 게시물 조회 API",
    response_model= list[PostReponse],                          # posts의 하나하나 Reponse를 검사해줌
)
async def get_posts_handler(
    session = Depends(get_async_session),   
):
    stmt = select(Post)
    result = await session.execute(stmt)                        # stmt를 execute(실행)한다.
    posts = result.scalars().all()                              # 조회한 데이터를 scalars로 바꾸는 코드
    return posts

    # OOP(객체 지향 프로그래밍) -> 개발자가 이해하기 편함
    # ORM -> 데이터를 객체로 다루겠다 / 데이터 베이스를 사용할때도 OOP를 쓰겠다.

@app.get(
    "/posts/search",                                                #.   ?q=python" : 쿼리 스트링 / ?key: value
    summary="게시물 검색 API",
    response_model=list[PostReponse],
)
async def search_post_handler(
    q: str = Query(min_length=2),                                   # q: str 타입힌트
    session = Depends(get_async_session),
):
    stmt = select(Post).where(
        or_(
            Post.title.contains(q),
            Post.content.contains(q),
        )
    )
    result = await session.execute(stmt)
    posts = result.scalars().all()
    return posts


# GET /posts/1
# {post_id}는 Path parameter (경로 매개변수)
@app.get(
        "/posts/{post_id}",
        summary="상세 게시물 조회 API",
        response_model=PostReponse,
)
        
async def get_post_handler(                                   # 얼리리턴 패턴으로 함수가 실행되기 전에 검사 실행
    post_id: int = Path(ge=1),                          # (ge=1, lt=3) : 1 이상 3 미만
    session = Depends(get_async_session),
):    
    stmt = select(Post).where(Post.id == post_id)
    result = await session.execute(stmt)
    post: Post | None = result.scalar()
    if post is None:
        raise HTTPException(
            status_code=404,
            detail="존재하지 않는 게시물입니다."
        )
    return post


# 요청 본문 (Request Body) : 
# HTTP 메세지에
# 시작줄, 헤더, 본문 -> Json으로 받아온다고 했었음.
# 요청 본문에 클라이언트가 요청 본문을 잘 보내고 있는지 검사를 하겠다.

# 게시물 생성 데이터 형식을 클래스로 표현
class CreatePostRequest(BaseModel):
    title: str = Field(examples=["Python"])
    content: str = Field(examples=["Python 배우기"])

def send_email(email_list):
    for email in email_list:
        time.sleep(3)
        print(f"{email}에게 새로운 이메일이 전송되었습니다.")

@app.post(          # post : 보내다
    "/posts",       # posts : 게시물들.
    summary="새로운 게시물 생성 API",
    response_model=PostReponse,                         # 누락된 값을 찾아주고, 불필요한 값은 제거  
    status_code=201,
)           
                                                        # 예시 ) "id": len(posts) + 1, 가 주석처리 되면 이 코드를 통해 서버가 알아차림

                                                        # Internal Server Error
async def create_new_post_handler(                            # body = CreatePostRequest(title=... , content=...)  / # 힌트로 클래스 이름도 쓸 수 있다.   
    body: CreatePostRequest,             
    background_tasks : BackgroundTasks,
    session = Depends(get_async_session),
):                                                      # -> 타입이 클래스면 얘로 만들어진 인스턴스여야한다.
    new_post = Post(title=body.title, content=body.content)
    session.add(new_post)                               # 파이썬 메모리에서 업데이트하는거라
    await session.commit()

    background_tasks.add_task(
        send_email, ["alex@example.com", "bob@example.com", "chris@example.com"]
    )   
    return new_post


    # # 100명한테 보내면 10초 / 100명 * 100ms = 10초
    # email_list = [...]
    # for emil in email_list:
    #     print("새로운 게시물이 등록되었습니다.")
    # 위에 리턴으로 받아버리면 함수는 종료되어서 이 코드는 돌아가지 않음.

    # -> BackgroundTasks 로 뒤에서 실행할 수 있다.
    # 장점: 중요한 응답은 처리하고, 뒤에서 빨리 해야하는 작업들을 할 수 있다.

    
    # new_posts = {
    #     "id": len(posts) + 1,                           # AUTO INCERMENT 오토인크리먼트
    #     "title": body.title,
    #     "content": body.content,
    #     "memo": "API 응답 시에는 빠져야하는 데이터",            # PostReponse에서 정의한 값만 나오기 때문에 출력되지 않음
    # }
    # posts.append(new_posts)
    # return new_posts 


class UpdatePostRequest(BaseModel):
    title: str | None = None                            # None 을 넣어서 옵셔널하게 해주기 (선택적) / 옵셔널 -> 선택적 -> 값을 안보내도 OK -> 기본값을 None으로 채워넣기
    content: str | None = None                          # = "defalut"로 채우면 뭐가 문젤까? : ??? 놓침 


@app.patch(
    "/posts/{post_id}",
    summary="게시물 수정 API",
    response_model=PostReponse
)
async def update_post_handler(
    post_id: int = Path(ge=1),
    body: UpdatePostRequest = Body(),
    session = Depends(get_async_session),
):
    stmt = select(Post).where(Post.id == post_id)
    result = await session.execute(stmt)
    post = result.scalar()

    if post is None:
        raise HTTPException(
            status_code=404, 
            detail="존재하지 않는 게시물입니다."
        )     
    await session.commit()
    return post

        # if body.title is not None:
        #     post.title = body.title
        # if body.content is not None:
        #     post.content = body.content

        
    

@app.delete(
    "/posts/{post_id}",
    summary= "게시물 삭제",
    status_code=204,
)
async def delete_post_handler(
    post_id: int = Path(ge=1),
    session = Depends(get_async_session),

    
):
    stmt = select(Post).where(Post.id == post_id)
    result = await session.execute(stmt)
    post = result.scalar()
    if post is None:
        # 존재하지 않으면 404
        raise HTTPException(
            status_code=404,
            detail="존재하지 않는 게시물입니다."
        )
    await session.delete(post)          # 삭제라는 작업 특성때문에 (연관객체 지우는 특성) await를 추가한다.
    await session.commit()



# 2. 데이터 수정
# elif를 쓰면 if에서 업데이트 되는 상황에서 content가 수정되지 않는다.
# if-if → 이것도 확인하고, 저것도 확인한다
# if-elif → 이것이 아니라면, 저것을 확인한다


# [ + ] -> 온도 높여주기로 약속 / 갑자기 온도를 낮추기로 바꾸면 사용자 입장에서는 당황스러움
# 어떤 데이터로 주기로 약속했으면 임의로 바꾸면 클라이언트 입장에서는 버그를 일으킬 수 있음.

# posts -> 여러개 순회 / 갑자기 articles -> 하나씩 순회로 바꿔버리면
# 짜놓은 코드들이 돌아가지 않음. 
# 일정하게 컨트롤 하기 위해서는 검사를 하고 주는게 안전함. => PostReponse 클래스 생성



# post_id = "1" / 문자열 취급하기 때문에 int로 숫자로 변환 . 
# return posts[int(post_id) -1]로 하면 
# http://127.0.0.1:8000/posts/hello / 즉 1, 2가 아닌 hello로 하면 오류가 남
# 코드를 바뀐뒤 새로고침하면 오류가 아닌 다른 화면이 보임.


# 하나하나 다 써줘야해서 불편
# @app.get("/posts/1")
# def get_first_post_handler():
#     return posts[0]

# @app.get("/posts/2")
# def get_second_post_handler():
#     return posts[1]


# # Routing: 길찾기
# # GET / 요청 -> root_headler 
# app = FastAPI()     # FastAPI 인스턴스를 app이라는 변수애 할당

# @app.get("/")       # 데코레이터
# def root_headler():
#     return {"ping" : "pong"}
