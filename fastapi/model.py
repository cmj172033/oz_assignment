# # 테이블에 연결시킬 클래스 정의
# # -> SQL 직접 작성하지 않고, 전부 클래스로 처리
# from datetime import datetime

# from sqlalchemy import String, Text, Integer, DateTime, func
# from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# # ORM 테이블을 정의하는 최상위 부모 클래스 / DeclarativeBase는 할아버지, Base는 부모
# class Base(DeclarativeBase):
#     ...

# # 게시물 데이터를 관리하는 클래스 테이블
# class Post(Base):
#     __tablename__ = "posts"                # 컬럼 정의

#     id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)       # autoincrement : 자동으로 1씩 증가하는 설정
#     title: Mapped[str] = mapped_column(String(100))
#     content: Mapped[str] = mapped_column(Text)      # 글자수 제한 x
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime,server_default=func.now()
#     )

# 테이블에 연결시킬 클래스 정의
# -> SQL 직접 작성하지 않고, 전부 클래스로 처리


from datetime import datetime

from sqlalchemy import String, Text, Integer, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# ORM 테이블 정의에 사용하는 최상위 부모 클래스
class Base(DeclarativeBase):
    ...


# 게시물 데이터를 관리하는 클래스/테이블
class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )