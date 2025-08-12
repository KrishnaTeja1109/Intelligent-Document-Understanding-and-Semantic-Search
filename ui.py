import streamlit as st

def _fmt_list(x):
    if not x:
        return "None"
    flat = []
    for item in x:
        if isinstance(item, (list, tuple)):
            flat.append(" ".join(map(str, item)))
        else:
            flat.append(str(item))
    return ", ".join(flat)

def render_ui(store):
    st.set_page_config(page_title="Intelligent Document Search", layout="wide")
    st.title("📄 Intelligent Document Search")

    # Sidebar for ingestion
    st.sidebar.header("📂 Document Ingestion")
    data_dir = st.sidebar.text_input("Directory Path", placeholder="Enter folder path containing documents")
    if st.sidebar.button("Ingest Documents"):
        if data_dir and store.ingest_directory(data_dir):
            st.sidebar.success(f"✅ Ingested documents from '{data_dir}'")
        else:
            st.sidebar.error("❌ Invalid directory path or ingestion failed")

    # Search section
    st.header("🔍 Search Documents")
    query = st.text_input("Enter your search query")
    top_k = st.slider("Top K Results", min_value=1, max_value=20, value=5)

    if st.button("Search"):
        if query.strip():
            results = store.search(query, top_k=top_k)
            if results:
                for r in results:
                    st.subheader(f"{r['title']} — Score: {r['score']:.4f}")
                    st.write(f"**ID:** {r['id']}")
                    st.write(f"**Path:** {r['path']}")
                    st.write(f"**Snippet:** {r['snippet']}")
                    st.write(f"**Entities:** {_fmt_list(r.get('entities'))}")
                    st.write(f"**Keywords:** {_fmt_list(r.get('keywords'))}")
                    st.markdown("---")
            else:
                st.warning("⚠ No results found.")
        else:
            st.warning("Please enter a search query.")