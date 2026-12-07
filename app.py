import gradio as gr
import json
import os

FILE_NAME = "flashcards.json"

DEFAULT_CARDS = [
    {"question": "What is Python?", "answer": "Python is a programming language."},
    {"question": "What is a computer?", "answer": "A computer is an electronic device."},
    {"question": "What is AI?", "answer": "AI stands for Artificial Intelligence."}
]


def load_cards():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as file:
                data = json.load(file)
                if isinstance(data, list):
                    return data
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_CARDS.copy()


def save_cards(cards):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(cards, file, indent=4, ensure_ascii=False)


def display_card(cards, index, show=False):
    if not cards:
        return "No flashcards available.", "Add a question to begin.", "No cards found."

    index = max(0, min(index, len(cards) - 1))
    question = cards[index]["question"]
    answer = cards[index]["answer"] if show else "Click Show Answer to reveal it."
    status = f"Card {index + 1} of {len(cards)}"
    return f"## {question}", answer, status


def navigate(cards, index, direction):
    if not cards:
        return "No flashcards available.", "Add a question to begin.", "No cards found.", 0

    new_index = (index + direction) % len(cards)
    question, answer, status = display_card(cards, new_index, False)
    return question, answer, status, new_index


def reveal(cards, index):
    question, answer, status = display_card(cards, index, True)
    return question, answer, status


def add_card(question, answer, cards, index):
    if not question.strip() or not answer.strip():
        q, a, status = display_card(cards, index)
        return cards, index, q, a, status, "Please enter both question and answer."

    cards = cards.copy()
    cards.append({"question": question.strip(), "answer": answer.strip()})
    save_cards(cards)
    new_index = len(cards) - 1
    q, a, status = display_card(cards, new_index)
    return cards, new_index, q, a, status, "Flashcard added successfully!"


def edit_card(question, answer, cards, index):
    if not cards:
        return cards, index, "No card available to edit."

    if not question.strip() or not answer.strip():
        return cards, index, "Please enter both question and answer."

    cards = cards.copy()
    cards[index] = {"question": question.strip(), "answer": answer.strip()}
    save_cards(cards)
    return cards, index, "Flashcard updated successfully!"


def delete_card(cards, index):
    if not cards:
        return cards, 0, "No flashcard to delete.", "Add a question to begin.", "No cards found."

    cards = cards.copy()
    cards.pop(index)
    save_cards(cards)

    new_index = min(index, len(cards) - 1) if cards else 0
    q, a, status = display_card(cards, new_index)
    return cards, new_index, q, a, status


with gr.Blocks(title="Flashcard Quiz App") as app:
    cards_state = gr.State(load_cards())
    index_state = gr.State(0)

    gr.Markdown("""
    # Flashcard Quiz App
    ### Learn and practice with question-and-answer cards.
    **Developer: Chaman Soni**
    """)

    question_display = gr.Markdown()
    answer_display = gr.Markdown("Click Show Answer to reveal it.")
    status_display = gr.Markdown()

    with gr.Row():
        show_btn = gr.Button("Show Answer", variant="primary")
        previous_btn = gr.Button("Previous")
        next_btn = gr.Button("Next")

    gr.Markdown("## Manage Flashcards")
    question_input = gr.Textbox(label="Question", placeholder="Enter a question")
    answer_input = gr.Textbox(label="Answer", placeholder="Enter the answer", lines=3)

    with gr.Row():
        add_btn = gr.Button("Add Flashcard")
        edit_btn = gr.Button("Edit Current Card")
        delete_btn = gr.Button("Delete Current Card", variant="stop")

    message = gr.Markdown()

    app.load(
        fn=lambda cards, idx: display_card(cards, idx),
        inputs=[cards_state, index_state],
        outputs=[question_display, answer_display, status_display]
    )

    show_btn.click(
        fn=reveal,
        inputs=[cards_state, index_state],
        outputs=[question_display, answer_display, status_display]
    )

    previous_btn.click(
        fn=lambda cards, idx: navigate(cards, idx, -1),
        inputs=[cards_state, index_state],
        outputs=[question_display, answer_display, status_display, index_state]
    )

    next_btn.click(
        fn=lambda cards, idx: navigate(cards, idx, 1),
        inputs=[cards_state, index_state],
        outputs=[question_display, answer_display, status_display, index_state]
    )

    add_btn.click(
        fn=add_card,
        inputs=[question_input, answer_input, cards_state, index_state],
        outputs=[cards_state, index_state, question_display, answer_display,
                 status_display, message]
    )

    edit_btn.click(
        fn=edit_card,
        inputs=[question_input, answer_input, cards_state, index_state],
        outputs=[cards_state, index_state, message]
    ).then(
        fn=lambda cards, idx: display_card(cards, idx),
        inputs=[cards_state, index_state],
        outputs=[question_display, answer_display, status_display]
    )

    delete_btn.click(
        fn=delete_card,
        inputs=[cards_state, index_state],
        outputs=[cards_state, index_state, question_display, answer_display,
                 status_display]
    )

app.launch()
