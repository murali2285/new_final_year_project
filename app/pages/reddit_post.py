"""
Reddit Post Analysis Page
Analyzes emotions in comments from a Reddit post
"""

import streamlit as st
import pandas as pd
from app.services.reddit_service import RedditService
from app.services.emotion_analyzer import get_emotion_analyzer
from app.utils.text_processor import TextProcessor
from app.utils.batch_processor import BatchProcessor
from app.utils.chart_builder import ChartBuilder
from app.utils.export_utils import ExportUtils
from app.session_state import SessionStateManager
from app.config import APIConfig, LimitsConfig
from datetime import datetime


def render():
    """Render Reddit post analysis page"""
    
    st.title("🔗 Reddit Post Analysis")
    st.markdown("Analyze emotions in comments from a Reddit post")
    
    # Check API credentials
    if not APIConfig.REDDIT_CLIENT_ID or not APIConfig.REDDIT_CLIENT_SECRET:
        st.error("❌ Reddit API credentials not configured. Please add them to your .env file.")
        st.info("Create an app at [Reddit Apps](https://www.reddit.com/prefs/apps)")
        return
    
    # Initialize service
    reddit_service = RedditService()
    
    if not reddit_service.validate_connection():
        st.error("❌ Failed to connect to Reddit API. Check your credentials.")
        return
    else:
        SessionStateManager.set_api_status('reddit', True)
    
    # Input section
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        post_input = st.text_input(
            "Reddit Post URL or ID:",
            placeholder="https://reddit.com/r/subreddit/comments/POST_ID or POST_ID",
            key="reddit_post_input"
        )
    
    with col2:
        max_comments = st.number_input(
            "Max comments:",
            min_value=10,
            max_value=LimitsConfig.MAX_COMMENTS_PER_POST,
            value=100,
            step=10
        )
    
    col1, col2 = st.columns(2)
    with col1:
        clean_text = st.checkbox("Clean comments", value=True, key="reddit_clean")
    with col2:
        remove_duplicates = st.checkbox("Remove duplicates", value=True, key="reddit_dedup")
    
    analyze_button = st.button("🔍 Analyze Post Comments", type="primary", use_container_width=True)
    
    if analyze_button and post_input.strip():
        post_id = RedditService.extract_post_id(post_input)
        
        if not post_id:
            post_id = post_input.strip()
        
        with st.spinner("Fetching post details..."):
            try:
                post_details = reddit_service.get_post_details(post_id)
                
                if not post_details:
                    st.error("❌ Post not found or inaccessible")
                    return
                
                st.success("✅ Post found!")
                
                with st.expander("📝 Post Information", expanded=True):
                    st.markdown(f"**Title:** {post_details['title']}")
                    st.markdown(f"**Subreddit:** r/{post_details['subreddit']}")
                    st.markdown(f"**Author:** u/{post_details['author']}")
                    st.markdown(f"**Score:** {post_details['score']} | **Comments:** {post_details['num_comments']}")
                
                # Fetch comments
                st.markdown("---")
                with st.spinner("Fetching comments..."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    def fetch_progress(current, total):
                        progress_bar.progress(min(current / total, 1.0))
                        status_text.text(f"Fetching: {current}/{total}")
                    
                    comments, metadata = reddit_service.get_post_comments(
                        post_id,
                        max_results=max_comments,
                        progress_callback=fetch_progress
                    )
                    
                    progress_bar.empty()
                    status_text.empty()
                
                if not comments:
                    st.warning("⚠️ No comments found")
                    return
                
                st.success(f"✅ Fetched {len(comments)} comments")
                
                # Process and analyze
                comment_texts = [c['text'] for c in comments]
                
                processed_texts = TextProcessor.process_batch(
                    comment_texts,
                    clean=clean_text,
                    remove_duplicates=remove_duplicates,
                    filter_short=True
                )
                
                if not processed_texts:
                    st.error("❌ No valid comments after processing")
                    return
                
                analyzer = get_emotion_analyzer()
                
                if not SessionStateManager.is_model_loaded():
                    with st.spinner("Loading model..."):
                        analyzer.load_model()
                        SessionStateManager.set_model_loaded(True)
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                def analyze_progress(current, total):
                    progress_bar.progress(current / total)
                    status_text.text(f"Analyzing: {current}/{total}")
                
                results = analyzer.analyze_batch(processed_texts, progress_callback=analyze_progress)
                
                progress_bar.empty()
                status_text.empty()
                
                # Create DataFrame
                df = BatchProcessor.create_dataframe_from_results(
                    processed_texts,
                    results,
                    metadata={
                        'post_id': post_id,
                        'subreddit': post_details['subreddit'],
                        'post_title': post_details['title']
                    }
                )
                
                # Store results
                SessionStateManager.add_analysis_result('reddit', {
                    'id': f"reddit_{post_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'data': df,
                    'metadata': metadata
                })
                
                # Display results
                st.markdown("---")
                st.success("✅ Analysis complete!")
                
                # Metrics
                col1, col2, col3, col4 = st.columns(4)
                emotion_counts = df['emotion'].value_counts()
                dominant = emotion_counts.index[0] if len(emotion_counts) > 0 else 'unknown'
                
                with col1:
                    st.metric("Comments", len(df))
                with col2:
                    st.metric("Dominant Emotion", dominant.upper())
                with col3:
                    st.metric("Avg Confidence", f"{df['confidence'].mean():.1%}")
                with col4:
                    st.metric("Unique Emotions", len(emotion_counts))
                
                # Visualizations
                st.markdown("---")
                tab1, tab2 = st.tabs(["Distribution", "Details"])
                
                with tab1:
                    col1, col2 = st.columns(2)
                    with col1:
                        fig_bar = ChartBuilder.create_emotion_bar_chart(emotion_counts.to_dict())
                        st.plotly_chart(fig_bar, use_container_width=True)
                    with col2:
                        fig_pie = ChartBuilder.create_emotion_pie_chart(emotion_counts.to_dict())
                        st.plotly_chart(fig_pie, use_container_width=True)
                
                with tab2:
                    st.dataframe(
                        df[['text', 'emotion', 'confidence']].style.format({'confidence': '{:.2%}'}),
                        use_container_width=True,
                        height=400
                    )
                
                # Export
                st.markdown("---")
                st.subheader("💾 Export")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.download_button("📄 CSV", ExportUtils.to_csv(df),
                        file_name=ExportUtils.generate_filename(f"reddit_{post_id}", "csv"),
                        mime="text/csv", use_container_width=True)
                with col2:
                    st.download_button("📋 JSON", ExportUtils.to_json(df),
                        file_name=ExportUtils.generate_filename(f"reddit_{post_id}", "json"),
                        mime="application/json", use_container_width=True)
                with col3:
                    st.download_button("📊 Excel", ExportUtils.to_excel(df),
                        file_name=ExportUtils.generate_filename(f"reddit_{post_id}", "xlsx"),
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True)
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")