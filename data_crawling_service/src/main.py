from fastapi import (
    FastAPI,
    HTTPException,
    BackgroundTasks,
    WebSocket,
    WebSocketDisconnect,
)
from crawl import crawl
from crawl_state import CrawlState
import schedule
import time
import threading
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from socket_manager import manager
import json
from pydantic import BaseModel
from fastapi import APIRouter


class TimeConfig(BaseModel):
    time: str


crawl_state = CrawlState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler_thread = threading.Thread(target=run_scheduler)
    scheduler_thread.daemon = True
    scheduler_thread.start()
    print("Scheduler đã được khởi động")
    yield


app = FastAPI(lifespan=lifespan)

# Tạo router với prefix /api/crawl
api_router = APIRouter(prefix="/api/crawl")


@api_router.websocket("/ws/status")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def background_crawl(is_user=False):
    crawl(is_user=is_user)


def schedule_crawl():
    if crawl_state.status.value not in ["running", "paused"]:
        print("Bắt đầu crawl tự động lúc 0h")
        crawl_state.set_running()
        background_crawl(is_user=False)


@api_router.post("/update-schedule-time")
def update_schedule_time(time_config: TimeConfig):
    try:
        current_config = {}
        with open("../utils/config.json", "r") as f:
            current_config = json.load(f)

        current_config["time_crawl_every_day"] = time_config.time

        with open("../utils/config.json", "w") as f:
            json.dump(current_config, f, indent=4)

        schedule.clear()
        schedule.every().day.at(time_config.time).do(schedule_crawl)

        return {
            "success": True,
            "message": f"Đã cập nhật thời gian chạy thành {time_config.time}",
            "next_run": schedule.next_run().strftime("%Y-%m-%d %H:%M:%S"),
        }
    except Exception as e:
        return {"success": False, "message": f"Lỗi: {str(e)}"}


with open("../utils/config.json", "r") as f:
    config = json.load(f)
schedule.every().day.at(config["time_crawl_every_day"]).do(schedule_crawl)


def run_scheduler():
    while True:
        schedule.run_pending()
        time.sleep(60)


@api_router.post("/crawlguest")
def crawlguest(background_tasks: BackgroundTasks):
    if crawl_state.status.value in ["running", "paused"]:
        raise HTTPException(
            status_code=400,
            detail="Đang có tiến trình crawl đang chạy hoặc tạm dừng",
        )

    background_tasks.add_task(background_crawl, False)
    crawl_state.set_running()
    return {
        "message": "Crawling đã bắt đầu",
        "status": crawl_state.get_status(),
    }


@api_router.post("/crawluser")
def crawluser(background_tasks: BackgroundTasks):
    if crawl_state.status.value in ["running", "paused"]:
        raise HTTPException(
            status_code=400,
            detail="Đang có tiến trình crawl đang chạy hoặc tạm dừng",
        )

    background_tasks.add_task(background_crawl, True)
    crawl_state.set_running()

    return {
        "message": "Crawling đã bắt đầu",
        "status": crawl_state.get_status(),
    }


@api_router.post("/pause")
def pause():
    if crawl_state.set_paused():
        return {
            "message": "Crawling đã tạm dừng",
            "status": crawl_state.get_status(),
        }
    else:
        raise HTTPException(
            status_code=400,
            detail="Không thể tạm dừng. Không có tiến trình crawl đang chạy.",
        )


@api_router.post("/resume")
def resume():
    if crawl_state.set_resumed():
        return {
            "message": "Crawling đã tiếp tục",
            "status": crawl_state.get_status(),
        }
    else:
        raise HTTPException(
            status_code=400,
            detail="Không thể tiếp tục. Không có tiến trình crawl đang tạm dừng.",
        )


@api_router.post("/stop")
def stop():
    if crawl_state.set_stopped():
        return {
            "message": "Crawling đã dừng và lưu trạng thái",
            "status": crawl_state.get_status(),
        }
    else:
        raise HTTPException(
            status_code=400,
            detail="Không thể dừng. Không có tiến trình crawl đang chạy hoặc tạm dừng.",
        )


@api_router.get("/status")
def get_status():
    return crawl_state.get_status()


@api_router.get("/schedule")
def get_schedule():
    next_run = schedule.next_run()
    if next_run:
        now = datetime.now()
        time_left = next_run - now
        return {
            "next_crawl": next_run.strftime("%Y-%m-%d %H:%M:%S"),
            "time_left_human": str(time_left).split(".")[0],
        }


# Đăng ký router với ứng dụng
app.include_router(api_router)
