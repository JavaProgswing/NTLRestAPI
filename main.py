from fastapi import FastAPI, WebSocket, Request
from fastapi.responses import StreamingResponse
import strawberry
from strawberry.fastapi import GraphQLRouter
import time

app = FastAPI()

users = []


# =====================================================
# REST
# =====================================================
@app.get("/user")
def get_user(RegNumber: str):
    for user in users:
        if user["RegNumber"] == RegNumber:
            return user
    return {"error": "User not found"}


@app.post("/users")
def create_user(user: dict):
    users.append(user)
    return {"created": user}


# =====================================================
# WEBSOCKET
# =====================================================
@app.websocket("/ws")
async def websocket(ws: WebSocket):
    await ws.accept()
    while True:
        msg = await ws.receive_text()
        await ws.send_text(f"Live echo: {msg}")


# =====================================================
# GRAPHQL TYPES
# =====================================================
@strawberry.type
class Course:
    SNo: str
    CourseCode: str
    CourseTitle: str
    Credit: str
    FacultyName: str
    Slot: str


@strawberry.type
class Student:
    RegNumber: str
    Name: str
    Batch: int
    Mobile: str
    Department: str
    Semester: int
    Courses: list[Course]


# =====================================================
# GRAPHQL QUERY
# =====================================================
@strawberry.type
class Query:

    @strawberry.field
    def student(self, reg_number: str) -> Student | None:
        for u in users:
            if u["RegNumber"] == reg_number:
                courses = [Course(**c) for c in u["Courses"]]

                return Student(
                    RegNumber=u["RegNumber"],
                    Name=u["Name"],
                    Batch=u["Batch"],
                    Mobile=u["Mobile"],
                    Department=u["Department"],
                    Semester=u["Semester"],
                    Courses=courses,
                )
        return None


schema = strawberry.Schema(query=Query)
app.include_router(GraphQLRouter(schema), prefix="/graphql")


# =====================================================
# SSE
# =====================================================
def event_stream():
    while True:
        yield f"data: server time {time.time()}\n\n"
        time.sleep(1)


@app.get("/events")
def events():
    return StreamingResponse(event_stream(), media_type="text/event-stream")


# =====================================================
# WEBHOOK
# =====================================================
@app.post("/webhook")
async def webhook(req: Request):
    data = await req.json()
    print("Webhook received:", data)
    return {"status": "received"}
