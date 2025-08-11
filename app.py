import os
import pandas as pd
import concurrent.futures
import streamlit as st
import streamlit.components.v1 as components


from database_utils import *
from generation import *

DATABASE_DIR = "data/train/train_databases"


# Page configuration
st.set_page_config(
    page_title="Insight Generation for Databases",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)


def main():
    # Main interface
    st.title("🗄️ Insight Generation for Databases")
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.header("📊 Database Selection")

        subfolders = list(sorted([name.strip() for name in os.listdir(DATABASE_DIR) if "." not in name]))
        selected_db = st.selectbox(
            "Choose a database to explore",
            subfolders,
            index=0
        )
        
        st.markdown("---")
        st.markdown("### 🔧 Features")
        st.markdown("""
        - 📋 View database statistics
        - 🔗 Visualize table relationships
        - 🔍 Support chart zooming
        - 🖱️ Support drag & drop
        """)


    mschema = fetch_mschema(DATABASE_DIR, selected_db)
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(calculate_database_stats, DATABASE_DIR, selected_db), 
            executor.submit(generate_mermaid_diagram, mschema)
        ]
        result = []
        for future in concurrent.futures.as_completed(futures):
            result.append(future.result())
        stats, mermaid_code = result


    # Main content area
    col1, col2 = st.columns([2, 2])

    with col1:
        st.header(f"📈 Statistics")
        
        # Display basic statistics
        col11, col12, col13 = col1.columns(3)
        col11.metric("Total Tables", stats["Total Tables"])
        col12.metric("Total Columns", stats["Total Columns"])
        col13.metric("Total Rows", stats["Total Rows"])

        st.subheader(f"📋 Table Details")
        # Display basic statistics
        for table_name, table_info in stats["tables"].items():
            with st.expander(f"📊 {table_name} ({table_info['row_count']:,} rows)"):
                columns_df = pd.DataFrame(table_info["columns"])
                st.dataframe(
                    columns_df,
                    use_container_width=True,
                    hide_index=True
                )


    with col2:
        st.header(f"🔗 Database Schema")

        # Display interactive Mermaid diagram
        html_content = create_interactive_mermaid(mermaid_code)
        components.html(html_content, height=650, width=600, scrolling=False)

        
if __name__ == "__main__":
    main()