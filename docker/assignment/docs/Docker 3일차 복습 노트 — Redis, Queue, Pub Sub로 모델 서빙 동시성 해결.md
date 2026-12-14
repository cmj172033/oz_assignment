# Docker 3일차 복습 노트 — Redis, Queue, Pub/Sub로 모델 서빙 동시성 해결

Dec 14, 2026 · @민주1

## ① 오늘의 학습 목표

오늘의 결론은 이거예요. **LLM 추론은 동시에 처리할 수 없으니, Redis를 사이에 두고 Queue로 일을 줄 세우고 Pub/Sub으로 결과를 돌려받는다.** 이 노트는 Notion 필기와 수업 중에 내가 짠 코드(`docker 복사본`)를 중심으로 썼고, PPT(29\~44쪽)와 강사님 GitHub 완성본은 빠진 부분을 채우는 데만 썼어요.

&#91;강의 내용\] 이번 과정의 목적은 **LLM을 활용한 웹 서비스 구축**이에요.

오늘 이해하고 넘어가야 할 것:

1. 왜 FastAPI 안에서 LLM을 바로 돌리면 문제가 생기는지 (동시성 문제)
2. Queue(대기열)가 무엇이고 왜 필요한지
3. Redis가 무엇인지, 그리고 Queue와 Pub/Sub을 어떻게 지원하는지
4. Pub/Sub으로 추론 결과를 FastAPI에 돌려주는 흐름
5. docker-compose에 redis와 worker 컨테이너를 추가하는 방법
6. Worker 수를 늘려(`--scale worker=2`) 대기열이 쌓이는 문제를 줄이는 방법

> 출처 표시: **\[강의 내용\]** = PPT 또는 강의(필기·화면)에서 실제로 다룬 것 / **\[이해를 위한 추가 설명\]** = 이해를 돕기 위해 덧붙인 비유·설명이에요. 필기와 다르게 고친 곳은 **✏️ 수정** 으로 표시했어요.

## ② 강의 내용 정리 (필기 순서)

### 1. 출발점: 데이터를 전달할 채널이 필요하다 = Pub/Sub

&#91;강의 내용\] 필기 첫 줄은 "데이터를 전달할 수 있는 채널이 필요하다 = pub/sub"이에요.

- **Publish**: 발행하다 / **Subscribe**: 구독하다
- 한 사람은 **채널(Channel)**을 구독하고, 다른 사람이 그 채널에 "신상품 판매 시작, 특가 할인!!!"을 발행하면 구독자가 받아요.

&#91;이해를 위한 추가 설명\] 유튜브 채널 구독과 같아요. 구독해 두면 새 영상이 올라올 때 알림이 와요.

### 2. 동시성을 대비한 아키텍처

&#91;강의 내용\] 필기에 넣어 둔 PPT 슬라이드 두 장이에요.

- **모델 추론을 별도 Worker로 분리하고 Queue로 요청을 전달**해요. Queue는 작업을 순서대로 쌓아 두고 하나씩 처리하는 구조예요.
- FastAPI는 요청을 받아 추론 작업을 Queue에 넣어요(**enqueue**).
- Worker는 Queue에서 작업을 하나씩 꺼내 추론해요(**dequeue**). 모델을 **독점**해서 쓰니까 상태가 꼬이지 않아요.
- 추론 결과는 다시 FastAPI로 **전달**해요(**Pub/Sub**). FastAPI는 그 결과를 클라이언트에게 응답해요.

필기 정리: **Redis를 이용하면 Queue와 Pub/Sub을 둘 다 구현할 수 있어요.**

### 3. Redis

&#91;강의 내용\]

- 이름은 **Re**mote **Di**ctionary **S**erver(리모트 딕셔너리 서버)에서 왔어요.
- 결론만 정리하면, Redis는 **데이터베이스의 일종**이고 **빠르게 조회해야 하는 데이터를 저장**해요. RAM에 저장하듯이요.

| 장점 | 단점 |
| --- | --- |
| 읽고 쓰는 게 빨라요 | 휘발성 데이터예요. 전기 공급이 끊기면 데이터가 사라져요 |

필기의 "단점: 내 컴퓨터를 벗어날 수 없다"는 **RAM이 휘발성이라서**(컴퓨터를 끄면 사라지니까) 데이터가 내 컴퓨터를 벗어날 수 없다는 뜻이에요.

&#91;이해를 위한 추가 설명\] Python의 `dict`를 여러 프로그램이 함께 쓸 수 있게 만든 서버라고 보면 쉬워요. 그래서 이름에 "Dictionary"가 들어가요.

이어서 수업에서는 Redis 컨테이너를 띄우고 redis-cli로 써 봤어요. 그 내용은 **③-1, ③-2**에 있어요. 그다음 폴더를 api/worker로 나눴어요(**③-3**). 이때 필기 포인트: **Dockerfile은 FastAPI 이미지를 만드는 파일이라 api 폴더에 들어가야 해요.**

### 4. 왜 이런 구조가 필요할까?

&#91;강의 내용\] 이번 과정의 목적은 **LLM을 활용한 웹 서비스 구축**이에요.

**CPU Bound vs I/O Bound**

| 구분 | 뜻 | 강의에서 든 예 |
| --- | --- | --- |
| CPU Bound (씨피유 바운드) | CPU를 많이 쓰는 작업 | 머신러닝 |
| I/O Bound (아이오 바운드) | 입력·출력을 기다리는 시간이 대부분인 작업 | 키보드 입력, HTTP 요청 |

**웹 서버의 구조적 한계**

- **웹 서버(Web Server)**는 여러 클라이언트의 요청을 처리하도록 설계됐어요. FastAPI(`fastapi dev`)도 웹 서버라서 요청 1, 2가 동시에 들어와도 함께 받을 수 있어요.
- 하지만 **fastAPI는 동시에 처리할 수 있어도 llama는 동시에 처리할 수 없어요.** 이게 구조의 한계예요.
- 그래서 **대기열(queue)**을 만들어요. FastAPI는 요청을 대기열에 넣고, llama는 하나씩 꺼내 처리해요.

&#91;강의 내용·PPT 보충\] llama가 동시에 처리하지 못하는 이유도 PPT 29쪽에 나와요. LLM은 내부 상태(KV cache, context 등)를 가지고 있어서 동시 요청에 안전하지 않아요(thread-safe하지 않음). 여러 요청이 같은 상태를 동시에 고치면(race condition) 답이 섞여요. 수업에서는 터미널 두 개로 같은 요청을 동시에 보내 이 문제를 재현했어요.

**대기열의 단점: Trade-off**

- 구조가 **복잡해져요.** FastAPI와 llama 둘만 있을 때보다 당연히 복잡해요.
- FastAPI가 초당 10개를 받고 llama가 초당 1개를 처리하면, **대기열에 초당 9개씩 주문이 쌓여요.**
- **해결 방법: 일할 수 있는 llama를 늘려요.** 토스트 가게라면 토스트 만드는 사람을 늘리는 거예요.

> ✏️ **수정**: 필기의 "llama의 일하는 속도가 초당 1초면"은 **초당 1개**가 맞아요(강의 화면: "요청 초당 1개").

&#91;PPT 보충\] llama를 늘리는 명령어는 `docker compose up --scale worker=2`예요(PPT 43쪽). 오늘 내 코드는 여기까지 가지 않았어요.

### 5. await와 Pub/Sub: 결과를 돌려받는 과정

&#91;강의 내용\] 강사님은 "Python이 뭐야?"라는 예시로 설명했어요.

1. 클라이언트(유저)가 "Python이 뭐야?"라고 질문해요.
2. FastAPI에 들어온 1번 코루틴은 llama의 추론 결과를 받을 때까지 **await(대기)**해요.
3. 작업은 대기열을 거쳐 llama에게 가요. llama가 "Python은 프로그래밍 …"이라고 답을 만들어요.
4. FastAPI는 결국 추론 결과를 받아야 해요. 그런데 **대기열로는 결과를 받을 수 없어서 Pub/Sub을 활용해요.**
5. FastAPI와 llama 사이에 채널이 열리면, **listen** 상태로 있던 FastAPI가 추론 결과를 받아 클라이언트에게 줘요. 이렇게 llama 같은 모델이 FastAPI에 추론 결과를 보내는 과정이 **publish**예요.

&#91;embedded content: 오늘 만든 구조 · FastAPI, Redis(Queue·채널), Worker\]

FastAPI는 Task를 Queue에 넣고 자기 채널을 들어요. llama(Worker)가 Task를 꺼내 추론하고, 만든 결과를 그 채널로 보내요.

> ✏️ **수정**: 필기의 "Pub/Sub을 활용해 **저장**합니다"는 "Pub/Sub을 활용해 **전달**합니다"가 더 정확해요. PPT 32쪽도 "추론 결과는 다시 FastAPI로 **전달**(Pub/Sub)"이라고 해요. \[이해를 위한 추가 설명\] Pub/Sub은 라디오 방송처럼 지금 듣고 있는 사람에게 흘려보낼 뿐 메시지를 보관하지 않아요.

### 6. 작업을 구분하는 식별자: UUID

&#91;강의 내용\] 결과가 다른 사람에게 가면 안 되니까, 작업마다 겹치지 않는 번호를 붙여요. 내 코드에서는 `task_id = str(uuid.uuid4())`이고, 주석은 "작업을 구분하는 식별자"예요. 필기에 UUID 예시 그림(`a9e86162-d472-11e8-b36c-ccaf789d94a0`)이 있어요.

&#91;이해를 위한 추가 설명\] 진동벨 번호처럼 "내 주문 결과는 이 번호로 와"라는 역할을 해요. UUID 각 칸(time\_low 등)의 뜻은 몰라도 돼요.

## ③ 실습 코드 및 설명 (수업 중 내 코드 기준)

수업 시간에 api는 대기열에 작업을 넣는(enqueue) 데까지 짰고, worker는 할 일을 주석으로 적어 둔 뼈대까지 짰어요. 아래 코드는 내 `docker 복사본` 폴더의 코드 그대로예요. 아직 짜지 않은 부분은 강사님 GitHub 완성본을 접어서 넣어 두었어요. 펼쳐서 참고하면 돼요.

### 1. docker-compose.yml

```yaml
# yml = yaml (야믈)

services:
  api:
    build: ./api                          # 이미지를 빌드하려면 도커가 필요함 .이라고 쓰면 같은 위치에 있기 때문에 알아서 찾음. 같은 경로가 아니면 파일 경로를 써줘야함.
    ports:
      - "9000:8000"                       # 포트 내부의 8000번 
    volumes:
      - ./api:/app                        # 현재폴더 전체를 동기화, 앱 전체에 들어감

  db:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: fastapi
    volumes:
      - local_db:/var/lib/mysql     # mySQL 경로 

  redis:
    image: redis:8

  worker:
    build: ./worker
    volumes:
      - ./worker:/app

volumes:
  local_db:
```

- `build: ./api`, `build: ./worker`: 이미지를 만들 Dockerfile이 있는 폴더예요. 주석대로 `.`이면 같은 폴더이고, 다른 폴더면 경로를 써요.
- `"9000:8000"`: 내 컴퓨터의 9000번 포트를 컨테이너 안의 8000번 포트에 연결해요. 그래서 내 컴퓨터에서는 `localhost:9000`으로 접속해요.
- `./api:/app`, `./worker:/app`: 내 폴더와 컨테이너의 `/app`을 동기화해요. 코드를 고치면 다시 빌드하지 않아도 컨테이너에 반영돼요.
- `image: redis:8`: Docker Hub의 공식 Redis 이미지를 그대로 써요. 직접 만들 게 없어서 `build`가 없어요.
- &#91;이해를 위한 추가 설명\] 내 redis에는 `ports`가 없어요. 컨테이너끼리는 서비스 이름(`redis://redis:6379`)으로 통신하니까 없어도 돼요. 포트는 내 컴퓨터에서 Redis에 바로 접속할 때만 필요해요. PPT는 `"6379:6379"`를 열어 둬요.
- &#91;PPT 보충\] PPT는 api에 `depends_on: [db, redis]`, worker에 `depends_on: [redis]`를 넣어요. 다른 컨테이너보다 redis를 먼저 띄우라는 뜻이에요. 내 파일에는 아직 없어요.

실행 순서(필기):

```bash
docker compose up -d                    # Docker Desktop을 연 뒤 실행 → redis:8 이미지를 받고 redis-1이 Started
docker exec -it docker-redis-1 bash     # redis 컨테이너 안으로 접속
redis-cli                               # Redis에 접속 → 127.0.0.1:6379> 프롬프트
```

Docker Desktop에서 `api-1`, `db-1`, `redis-1`이 running인지 확인해요.

### 2. redis-cli로 기본 명령어 써 보기

&#91;강의 내용\] 어떤 데이터를 키로 저장하고 꺼내는 게 Redis의 기본 기능이에요.

```
127.0.0.1:6379> SET name alex
OK
127.0.0.1:6379> GET name
"alex"
127.0.0.1:6379> INCR age
(integer) 21
127.0.0.1:6379> DEL age
(integer) 1
127.0.0.1:6379> DEL name
(integer) 1
127.0.0.1:6379> GET name
(nil)
```

| 명령어 | 하는 일 | 결과의 의미 |
| --- | --- | --- |
| `SET key value` | 값 저장 | `OK` = 저장됨 |
| `GET key` | 값 꺼내기 | 값이 없으면 `(nil)` |
| `INCR key` | 숫자를 1 증가 | 증가한 뒤의 값 |
| `DEL key` | 값 삭제 | 지운 개수(`1`) |

- 값을 지운 뒤 `GET`하면 `(nil)`이 나와요. 원래 없던 키도 `(nil)`이에요. `null`, `None`과 같은 뜻이에요.

&#91;강의 내용\] **Queue 만들기**: 왼쪽에 넣고(`LPUSH`) 오른쪽에서 꺼내면(`RPOP`) 먼저 넣은 것이 먼저 나와요.

```
127.0.0.1:6379> LPUSH queue job1
(integer) 1
127.0.0.1:6379> LPUSH queue job2
(integer) 2
127.0.0.1:6379> LPUSH queue job3
(integer) 3
127.0.0.1:6379> RPOP queue
"job1"
127.0.0.1:6379> RPOP queue
"job2"
127.0.0.1:6379> RPOP queue
"job3"
```

- `LPUSH` 결과의 숫자는 지금 대기열에 쌓인 작업 개수예요.
- &#91;이해를 위한 추가 설명\] 은행 번호표 줄과 같아요. 새 손님은 줄 뒤(왼쪽)에 서고, 창구는 맨 앞(오른쪽) 손님부터 불러요.

### 3. Dockerfile 두 개와 .dockerignore

`api/Dockerfile`:

```dockerfile
FROM python:3.14-slim
WORKDIR /app
COPY main.py main.py 
COPY connection.py connection.py
RUN pip install "fastapi[standard]" sqlalchemy pymysql cryptography redis
CMD ["fastapi", "run", "--reload"]
```

- `FROM`: 베이스 이미지예요. `-slim`은 불필요한 것을 뺀 가벼운 버전이에요.
- `COPY main.py main.py`: 필요한 파일만 하나씩 컨테이너로 복사해요.
- `RUN pip install ... redis`: api에서도 Redis에 작업을 넣어야 하니까 `redis` 라이브러리를 설치해요.
- `CMD ["fastapi", "run", "--reload"]`: 컨테이너가 시작되면 FastAPI 서버를 켜요. `--reload`는 코드가 바뀌면 서버를 자동으로 다시 켜요.

`worker/Dockerfile`:

```dockerfile
FROM python:3.14
WORKDIR /app
COPY . .                
# ㄴ> 폴더 안에 있는 내용을 copy 하라는 뜻
RUN pip install llama-cpp-python redus
CMD ["python", "-u", "main.py"]
```

- `COPY . .`: worker 폴더의 내용을 통째로 `/app`에 복사해요.
- `CMD ["python", "-u", "main.py"]`: worker의 main.py를 실행해요. `-u`는 print 출력을 바로바로 보여 주는 옵션이에요.

> ✏️ **수정**: `RUN pip install llama-cpp-python redus`의 `redus`는 오타예요. **`redis`**로 고쳐야 해요. 이대로 빌드하면 "redus라는 패키지를 찾을 수 없다"는 오류가 나요.

> ✏️ **수정**: `.dockerignore`가 `worker/models/` 폴더 안에 있어요. **`worker/.dockerignore`로 옮겨야 해요.** compose가 `build: ./worker`로 빌드하니까, Docker는 worker 폴더 맨 위에 있는 `.dockerignore`만 읽어요. 내용(`models/`)은 그대로 두면 돼요.

&#91;강의 내용\] 모델 파일은 너무 커서 이미지에 넣지 않고(`.dockerignore`로 제외) 볼륨으로 연결해요. 내 compose의 `./worker:/app` 덕분에 `worker/models` 폴더가 컨테이너의 `/app/models`로 보여요.

### 4. api/main.py: 작업을 대기열에 넣기

```python
import redis
import json
import uuid

from fastapi import FastAPI, Body

redis_client = redis.from_url(      # SET, GET ...
    "redis://redis:6379",
    decode_responses=True,
)

app = FastAPI(title="도커 컨테이너 서버")

@app.post(
    "/chats",
    summary="Llama 호출 API",
)
def llama_chat_handler(
    user_prompt: str = Body(embed=True),
):
    # [0] 채널 구독 (subscribe)
    task_id = str(uuid.uuid4())

    # [1] 대기열에 작업을 enqueue / 주문서를 쌓는다.
    task = {
        "task_id": task_id,             # 작업을 구분하는 식별자
        "prompt": user_prompt,
    }
    # task를 JSON으로 변환해서, 대기열에 enqueue
    redis_client.lpush("task_queue", json.dumps(task))

    # [2] 채널에서 결과를 기다림 (listen)
    # [3] 클라이언트애개 응답
    return
```

| 코드 | 역할 |
| --- | --- |
| `redis.from_url("redis://redis:6379", decode_responses=True)` | Redis에 연결해요. 주소의 `redis`는 compose의 서비스 이름이에요. `decode_responses=True`면 결과를 bytes가 아니라 문자열로 받아요 |
| `@app.post("/chats")` | `POST /chats` 요청을 이 함수가 처리해요 |
| `Body(embed=True)` | 요청 본문을 `{"user_prompt": "..."}` 모양으로 받아요 |
| `task_id = str(uuid.uuid4())` | 이 작업만의 고유 번호를 만들어요. 나중에 이 번호를 채널 이름으로 써요 |
| `task = {...}` | 주문서예요. 누구의 작업인지(`task_id`)와 질문(`prompt`)을 담아요 |
| `json.dumps(task)` | Redis에는 dict를 그대로 넣을 수 없어서 JSON 문자열로 바꿔요 |
| `lpush("task_queue", ...)` | `task_queue`라는 대기열의 왼쪽에 주문서를 넣어요(**enqueue**) |

- 지금 상태: \[0\]의 주석은 "채널 구독"인데, 코드는 아직 `task_id`만 만들고 구독은 하지 않아요. \[2\] listen과 \[3\] 응답도 비어 있어서 지금은 응답으로 `null`이 돌아와요.

* &#91;완성본 참고\] 강사님 GitHub의 api/main.py

  ```python
  import uuid
  import json
  
  from fastapi import FastAPI, Body
  from fastapi.responses import StreamingResponse
  from redis import asyncio as aredis
  
  
  redis_client = aredis.from_url("redis://redis:6379", decode_responses=True)
  
  app = FastAPI()
  
  @app.post("/chats")
  async def generate_chat_handler(
      user_input: str = Body(..., embed=True),
  ):
      # 1) 요청 본문: user_input 
      # 2) 채널 구독
      channel = str(uuid.uuid4())
      pubsub = redis_client.pubsub()
      await pubsub.subscribe(channel)
  
      # 3) Queue를 통해 Worker에 Task를 전달(enqueue)
      task = {"channel": channel, "user_input": user_input}
      await redis_client.lpush("queue", json.dumps(task))
  
      # 4) 채널 메시지 읽고, 토큰 반환
      async def event_generator():
          async for message in pubsub.listen():
              if message["type"] != "message":
                  continue
              
              token = message["data"]
              if token == "[DONE]":
                  break
              yield token
          
          await pubsub.unsubscribe(channel)
          await pubsub.close()
  
      return StreamingResponse(
          event_generator(),
          media_type="text/event-stream",
      )
  ```

  | 내 코드 | 완성본 | 같은 역할 |
  | --- | --- | --- |
  | `user_prompt` | `user_input` | 사용자 질문 |
  | `task_id` | `channel` | 작업 번호이자 채널 이름 |
  | `"prompt"` | `"user_input"` | 주문서 안의 질문 키 |
  | `"task_queue"` | `"queue"` | 대기열 이름 |
  | `redis` + `def` | `aredis` + `async def` | Redis 연결과 핸들러 |
  - &#91;0\] 구독: `pubsub.subscribe(channel)`로 채널을 먼저 구독해요. \[이해를 위한 추가 설명\] 구독을 enqueue보다 **먼저** 해야 해요. Pub/Sub은 메시지를 보관하지 않아서, 구독하기 전에 온 결과는 사라져요.
  - &#91;2\] listen: `pubsub.listen()`으로 채널에 오는 메시지를 계속 들어요. `"[DONE]"`이 오면 멈춰요.
  - &#91;3\] 응답: `yield token` + `StreamingResponse`로 토큰이 올 때마다 바로 클라이언트에 흘려보내요.
  - 완성본은 `async def`와 비동기 Redis(`aredis`)를 써요. \[이해를 위한 추가 설명\] 결과를 기다리는(await) 동안 서버가 다른 요청도 받을 수 있게 하려는 거예요.

### 5. worker/main.py: 주방의 요리사

```python
print("Worker")

# 주방에서 일하는 요리사 입장에서 생각해보기
# [1] 기본 준비 (모델 읽기)

# [2] 작업큐에서 dequeue / 작업이라는건 유저프롬프트
# [3] 추론 (요리)
# [4] 결과를 publish (알려주기)

# [2] ~ [4] 반복
```

&#91;강의 내용\] worker는 주방의 요리사예요.

1. **기본 준비**: 모델을 읽어요(요리 도구 준비).
2. **dequeue**: 작업 큐에서 주문서(유저 프롬프트)를 하나 꺼내요.
3. **추론**: 요리해요.
4. **publish**: 다 된 결과를 알려 줘요.
5. 2\~4를 계속 반복해요.

- 지금은 `print("Worker")`만 실행돼요. 이어서 짤 때는 api와 이름을 맞춰야 해요. 대기열 이름 `"task_queue"`, 주문서 키 `"task_id"`와 `"prompt"`가 같아야 worker가 작업을 꺼내 읽을 수 있어요.

* &#91;완성본 참고\] 강사님 GitHub의 worker/main.py

  ```python
  import json
  import redis
  from llama_cpp import Llama
  
  
  redis_client = redis.from_url(
      "redis://redis:6379", 
      decode_responses=True,
      socket_timeout=None,
  )
  
  llm = Llama(
      model_path="./models/Llama-3.2-1B-Instruct-Q4_K_M.gguf",
      n_ctx=4096,
      n_threads=2,
      verbose=False,
      chat_format="llama-3",
  )
  
  SYSTEM_PROMPT = (
      "You are a concise assistant. "
      "Always reply in the same language as the user's input. "
      "Do not change the language. "
      "Do not mix languages."
  )
  
  
  def run():
      while True:
          # 1) Queue에서 task를 dequeue
          _, task = redis_client.brpop("queue")
  
          task_data: dict = json.loads(task)
  
          # 2) (반복) 추론 -> 토큰 -> Publish
          response_generator = llm.create_chat_completion(
              messages=[
                  {"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": task_data["user_input"]},
              ],
              max_tokens=256,
              temperature=0.7,
              stream=True,
          )
  
          channel = task_data["channel"]
          for chunk in response_generator:
              token = chunk["choices"][0]["delta"].get("content")
              if token:
                  redis_client.publish(channel, token)
  
          # 3) 추론 종료 알림: [Done] 메시지 전송
          redis_client.publish(channel, "[DONE]")
  
  
  # 이 파일이 직접 실행한 경우에만, run() 호출
  if __name__ == "__main__":
      run()
  ```

  | 요리사 단계 | 완성본 코드 |
  | --- | --- |
  | \[1\] 기본 준비 | `llm = Llama(model_path=..., n_ctx=4096, n_threads=2, ...)` 모델 파일을 불러와요. `n_ctx`는 한 번에 기억할 수 있는 토큰 양, `n_threads`는 쓸 CPU 스레드 수예요 |
  | \[2\] dequeue | `brpop("queue")`: 대기열 오른쪽에서 꺼내요. 비어 있으면 생길 때까지 **기다려요**. `RPOP`의 기다리는(Blocking) 버전이에요 |
  | \[3\] 추론 | `create_chat_completion(..., stream=True)`: 답을 토큰 단위로 조금씩 만들어요. `max_tokens=256`은 최대 길이, `temperature=0.7`은 답의 다양성이에요 |
  | \[4\] publish | `publish(channel, token)`: 토큰을 그 작업의 채널로 보내고, 끝나면 `"[DONE]"`을 보내요 |
  | 반복 | `while True:` 안에서 \[2\]\~\[4\]를 계속해요 |
  - `SYSTEM_PROMPT`는 "짧게, 사용자와 같은 언어로 답해라"라는 기본 지시예요.
  - worker 하나는 작업을 하나 끝내야 다음 작업을 꺼내요. 그래서 모델 하나를 두 요청이 동시에 쓰는 일이 생기지 않아요.

### 6. 동시성 테스트 (PPT 30·44쪽)

&#91;강의 내용\] 터미널을 세로로 나누고(`cmd + d`), 두 패널에 동시에 입력(`cmd + shift + i`)해서 같은 요청을 동시에 보내요. 두 답이 섞이지 않고 각자 제대로 나오면 성공이에요. worker를 늘리려면 `docker compose up --scale worker=2`를 써요.

내 코드 기준 테스트 명령어예요. 포트는 compose의 `9000`, 주소는 `/chats`, 본문 키는 `user_prompt`예요.

```bash
curl -N -X POST http://127.0.0.1:9000/chats \
 -H "Content-Type: application/json" \
 -d '{"user_prompt": "너의 신년 계획에 대해서 얘기해줘"}'
```

- 지금 코드로 보내면 대기열에 작업만 쌓이고 `null`이 돌아와요. \[2\] listen, \[3\] 응답, worker까지 완성해야 실제 답이 와요.
- &#91;이해를 위한 추가 설명\] PPT의 명령어(`/generate`, 포트 8000, 본문 `'"..."'`)는 강사님 코드 기준이라 내 코드와 달라요. curl 명령어는 항상 내 `api/main.py`의 `@app.post(...)` 주소와 `Body` 이름, 내 `docker-compose.yml`의 `ports`에 맞춰야 해요.

## ④ 헷갈리기 쉬운 개념 비교

### Queue vs Pub/Sub — 둘 다 Redis인데 뭐가 달라요?

| 구분 | Queue (대기열) | Pub/Sub (발행/구독) |
| --- | --- | --- |
| 방향 | FastAPI → Worker (일을 맡김) | Worker → FastAPI (결과를 돌려줌) |
| 받는 쪽 | 꺼내 간 Worker **한 명**만 받아요 | 채널을 구독 중인 **모두**가 받아요 |
| 보관 | 꺼낼 때까지 쌓여 있어요 | 보관하지 않아요. 듣고 있을 때만 받아요 |
| 명령어 | `LPUSH` / `RPOP`, `BRPOP` | `SUBSCRIBE`·`listen` / `PUBLISH` |
| 비유 | 은행 번호표 대기줄 | 라디오 방송, 구독 알림 |

&#91;이해를 위한 추가 설명\] "받는 쪽"과 "보관" 칸은 Redis 동작을 바탕으로 덧붙였어요. 강의에서 꼭 외우라고 한 내용은 아니고, 방향(일 맡기기 vs 결과 돌려받기)만 확실히 구분하면 돼요.

### RPOP vs BRPOP

- `RPOP`: 지금 꺼낼 게 없으면 바로 `(nil)`을 돌려줘요.
- `BRPOP`: 꺼낼 게 생길 때까지 **기다려요**. 그래서 Worker의 `while True` 안에서 써요. 바쁘게 계속 물어보지 않고 조용히 기다리기 때문이에요.

### LPUSH와 RPOP의 방향

왼쪽(L)에 넣고 오른쪽(R)에서 꺼내니까 **먼저 넣은 job1이 먼저 나와요.** 같은 쪽(LPUSH + LPOP)으로 넣고 빼면 마지막에 넣은 것이 먼저 나와서 대기열이 되지 않아요. \[이해를 위한 추가 설명\]

### aredis (api) vs redis (worker)

|  | api/main.py | worker/main.py |
| --- | --- | --- |
| 가져오는 것 | `from redis import asyncio as aredis` | `import redis` |
| 방식 | 비동기 (`await` 사용) | 일반(동기) |
| 이유 | FastAPI는 여러 요청을 기다리며 동시에 처리해야 해요 | Worker는 한 번에 Task 하나만 처리하면 돼요 |

수업 중 내 코드는 api에서도 일반 `redis`와 `def`를 썼어요(작업을 넣기만 하는 단계라서요). 완성본은 결과를 listen하며 기다리는 동안 다른 요청을 막지 않으려고 `aredis`와 `async def`로 바꿔요.

### Image vs Container (복습)

Image는 실행 환경의 설계도(정적인 파일)이고, Container는 이미지를 실제로 실행한 것이에요. `--scale worker=2`는 **같은 worker 이미지로 컨테이너를 2개** 띄운다는 뜻이에요.

### 볼륨으로 연결 vs 이미지에 포함

코드와 라이브러리는 이미지에 넣지만(`COPY`, `RUN pip install`), 큰 모델 파일은 `.dockerignore`로 빼고 **볼륨으로 연결**해요. 이미지가 가벼워지고, 모델을 바꿔도 이미지를 다시 빌드하지 않아도 돼요.

## ⑤ 핵심 용어 총정리

| 용어 | 발음 | 뜻 |
| --- | --- | --- |
| Concurrency | 컨커런시 (동시성) | 여러 요청이 같은 시간대에 함께 처리되는 것이에요. |
| Thread-safe | 스레드 세이프 | 여러 작업이 동시에 써도 문제가 없는 상태예요. LLM 모델은 thread-safe하지 않아요. |
| Race condition | 레이스 컨디션 | 여러 작업이 같은 데이터를 동시에 고쳐서 결과가 꼬이는 현상이에요. |
| KV cache | 케이브이 캐시 | 모델이 답을 만드는 동안 앞 내용을 기억해 두는 내부 저장 공간이에요. 내부 상태의 예예요. |
| CPU Bound | 씨피유 바운드 | CPU 계산이 대부분인 작업이에요(예: 머신러닝). |
| I/O Bound | 아이오 바운드 | 입력·출력을 기다리는 시간이 대부분인 작업이에요(예: 키보드 입력, HTTP 요청). |
| Worker | 워커 | 모델 추론만 전담하는 별도 프로그램(컨테이너)이에요. |
| Inference | 인퍼런스 (추론) | 학습된 모델로 답을 만들어 내는 과정이에요. |
| Queue | 큐 (대기열) | 작업을 순서대로 쌓아 두고 하나씩 처리하는 구조예요. |
| Enqueue / Dequeue | 인큐 / 디큐 | 대기열에 넣기 / 대기열에서 꺼내기예요. |
| Task | 태스크 | 대기열에 넣는 작업 하나예요. 여기서는 `{channel, user_input}`이에요. |
| Redis | 레디스 | Remote Dictionary Server예요. 메모리 기반의 빠른 key:value 저장소이고 Queue와 Pub/Sub을 지원해요. |
| Volatile | 볼러타일 (휘발성) | 전원이 꺼지면 데이터가 사라지는 성질이에요. |
| Pub/Sub | 펍섭 | Publish(발행)/Subscribe(구독)예요. 채널을 통해 메시지를 보내고 받는 방식이에요. |
| Channel | 채널 | Pub/Sub에서 메시지가 오가는 통로예요. 요청마다 UUID로 이름을 지어요. |
| UUID | 유유아이디 | 겹치지 않는 고유 식별 번호예요(`uuid.uuid4()`). |
| await | 어웨이트 | 비동기 코드에서 "결과가 올 때까지 기다려"라는 뜻이에요. 기다리는 동안 서버는 다른 요청을 처리할 수 있어요. |
| Coroutine | 코루틴 | `async def`로 만든 함수예요. 기다리는 동안 멈췄다가 이어서 실행할 수 있어요. |
| Streaming | 스트리밍 | 답을 한 번에 주지 않고 토큰 단위로 흘려보내는 방식이에요(`StreamingResponse`). |
| Token | 토큰 | 모델이 만들어 내는 글자 조각 단위예요. |
| Trade-off | 트레이드오프 | 하나를 얻으면 다른 하나를 잃는 관계예요. 대기열은 동시성 문제를 해결하는 대신 구조가 복잡해져요. |
| .dockerignore | 도커이그노어 | 이미지를 빌드할 때 넣지 않을 파일·폴더를 적는 파일이에요. |
| --scale | 스케일 | 같은 서비스의 컨테이너 개수를 정하는 compose 옵션이에요. |

## ⑥ 오늘의 핵심 복습

1. **fastAPI는 동시에 처리할 수 있지만 llama는 동시에 처리할 수 없어요.** 그래서 llama(추론)를 별도 **Worker**로 분리하고 **대기열(queue)**을 만들어요.
2. **Queue** = 작업을 순서대로 쌓고 하나씩 처리하는 구조예요. FastAPI가 enqueue(`lpush`)하고 Worker가 dequeue해요.
3. **Pub/Sub** = 데이터를 전달할 채널이에요. FastAPI는 await하며 채널을 listen하고, llama가 추론 결과를 publish해요. 대기열로는 결과를 받을 수 없어서 Pub/Sub을 써요.
4. **Redis** = Remote Dictionary Server예요. DB의 일종이고 빠르게 조회할 데이터를 RAM처럼 저장해요. Queue와 Pub/Sub을 둘 다 구현할 수 있어요.
5. Redis 장점은 읽고 쓰기가 빠른 것, 단점은 **휘발성**이에요. 데이터가 내 컴퓨터를 벗어날 수 없어요.
6. **대기열의 단점은 Trade-off예요.** 구조가 복잡해지고, 초당 10개를 받는데 초당 1개를 처리하면 초당 9개씩 쌓여요. 해결책은 llama 늘리기예요.
7. 작업마다 **UUID**로 고유 번호(`task_id`)를 붙여서 결과가 맞는 사람에게 가게 해요.
8. **compose 구성**: api(`build: ./api`, `9000:8000`), db, redis(`image: redis:8`), worker(`build: ./worker`). Dockerfile은 각 폴더 안에 두고, 큰 모델 파일은 `.dockerignore`로 빼고 볼륨으로 연결해요.
9. **redis-cli 기본기**: `SET`/`GET`/`INCR`/`DEL`, 없는 값은 `(nil)`. `LPUSH`로 넣고 `RPOP`으로 빼면 먼저 넣은 게 먼저 나와요.

### 내 코드에서 할 일

- [ ] `worker/Dockerfile`의 `redus`를 `redis`로 고치기
- [ ] `.dockerignore`를 `worker/models/`에서 `worker/`로 옮기기
- [ ] `api/main.py`에 \[0\] 채널 구독, \[2\] listen, \[3\] 응답 이어서 작성하기
- [ ] `worker/main.py`의 \[1\]\~\[4\] 작성하기. 대기열 이름 `task_queue`와 주문서 키 `task_id`, `prompt`를 api와 똑같이 맞추기
- [ ] (선택) compose에 `depends_on` 추가하기. api는 db·redis, worker는 redis
