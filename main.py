from document_store import DocumentStore
from ui import render_ui
import os
os.environ["OMP_NUM_THREADS"] = "1"

def main():
    store = DocumentStore()
    render_ui(store)

if __name__ == "__main__":
    main()