"""파일에 할 일을 저장하고 다시 읽어오는 간단한 Streamlit Todo 앱.

실행: uv run streamlit run _10_streamlit/02_practice/my_todo_list.py
할 일은 같은 폴더의 todos.json 파일에 자동 저장됩니다.
"""

import json
from pathlib import Path

import streamlit as st


# 앱 파일과 같은 폴더에 데이터 파일을 둡니다.
TODO_FILE = Path(__file__).with_name("todos.json")


def load_todos() -> list[dict[str, str | bool]]:
    """저장 파일을 읽습니다. 파일이 없거나 내용이 잘못되었으면 빈 목록을 반환합니다."""
    if not TODO_FILE.exists():
        return []

    try:
        with TODO_FILE.open("r", encoding="utf-8") as file:
            todos = json.load(file)
        # JSON 데이터가 예상한 목록 형식인지 확인합니다.
        if isinstance(todos, list):
            return [
                {"text": str(todo.get("text", "")), "done": bool(todo.get("done", False))}
                for todo in todos
                if isinstance(todo, dict) and todo.get("text")
            ]
    except (OSError, json.JSONDecodeError) as error:
        st.error(f"저장된 할 일 파일을 읽지 못했습니다: {error}")
    return []


def save_todos() -> None:
    """현재 할 일 목록을 JSON 파일에 저장합니다."""
    with TODO_FILE.open("w", encoding="utf-8") as file:
        json.dump(st.session_state.todos, file, ensure_ascii=False, indent=2)


# 페이지 설정은 다른 Streamlit 명령보다 먼저 호출해야 합니다.
st.set_page_config(page_title="나의 Todo List", page_icon="✅")

# Streamlit은 화면이 갱신될 때마다 이 파일을 처음부터 다시 실행합니다.
# 그래서 최초 실행 때만 파일을 읽어 session_state에 보관합니다.
if "todos" not in st.session_state:
    st.session_state.todos = load_todos()


st.title("✅ 나의 Todo List")
st.caption("할 일은 입력 즉시 todos.json 파일에 저장됩니다.")


def add_todo() -> None:
    text = st.session_state.new_todo.strip()
    if text:
        st.session_state.todos.append({"text": text, "done": False})
        save_todos()
        st.session_state.new_todo = ""


st.text_input(
    "새로운 할 일",
    placeholder="예: 파이썬 공부하기",
    key="new_todo",
    on_change=add_todo,
)

if not st.session_state.todos:
    st.info("등록된 할 일이 없습니다. 위 입력 칸에 할 일을 적어 보세요!")
else:
    completed = sum(todo["done"] for todo in st.session_state.todos)
    st.write(f"진행 상황: {completed} / {len(st.session_state.todos)} 완료")

    for index, todo in enumerate(st.session_state.todos):
        # 체크박스를 바꾸면 완료 상태를 갱신한 뒤 파일에 저장합니다.
        def update_done(todo_index: int = index, key: str = f"todo_{index}") -> None:
            st.session_state.todos[todo_index]["done"] = st.session_state[key]
            save_todos()

        st.checkbox(
            todo["text"],
            value=todo["done"],
            key=f"todo_{index}",
            on_change=update_done,
        )

    if st.button("완료한 할 일 삭제"):
        st.session_state.todos = [todo for todo in st.session_state.todos if not todo["done"]]
        save_todos()
        st.rerun()
