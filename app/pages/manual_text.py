"""
Manual Text Input Page
Allows users to input text directly for emotion analysis
"""

import streamlit as st
import pandas as pd
from app.services.emotion_analyzer import get_emotion_analyzer
from app.utils.text_processor import TextProcessor
from app.utils.batch_processor import BatchProcessor
from app.utils.chart_builder import ChartBuilder
from app.utils.export_utils import ExportUtils
from app.session_state import SessionStateManager
from datetime import datetime


def render():
    """Render manual text input page"""
    
    st.title("📝 Manual Text Analysis")
    st.markdown("Enter text directly or paste multiple lines for batch emotion analysis")
    
    # Input tabs
    tab1, tab2 = st.tabs(["Single Text", "Batch Input"])
    
    # Tab 1: Single Text Analysis
    with tab1:
        render_single_text_analysis()
    
    # Tab 2: Batch Text Analysis
    with tab2:
        render_batch_text_analysis()


def render_single_text_analysis():
    """Render single text analysis interface"""
    
    st.subheader("Single Text Analysis")
    
    # Text input
    text_input = st.text_area(
        "Enter your text:",
        height=150,
        placeholder="Type or paste text here for emotion analysis...",
        key="single_text_input"
    )
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        analyze_button = st.button("🔍 Analyze", type="primary", use_container_width=True)
    
    with col2:
        clean_text = st.checkbox("Clean text (remove URLs, mentions)", value=True)
    
    if analyze_button and text_input.strip():
        with st.spinner("Analyzing emotion..."):
            try:
                # Clean text if requested
                processed_text = TextProcessor.clean_text(text_input) if clean_text else text_input
                
                if len(processed_text.strip()) < 3:
                    st.error("❌ Text too short for analysis (minimum 3 characters)")
                    return
                
                # Get analyzer
                analyzer = get_emotion_analyzer()
                
                # Load model if not loaded
                if not SessionStateManager.is_model_loaded():
                    with st.spinner("Loading emotion model... (first time may take a minute)"):
                        analyzer.load_model()
                        SessionStateManager.set_model_loaded(True)
                
                # Analyze
                result = analyzer.analyze_single(processed_text)
                
                # Display results
                st.success("✅ Analysis complete!")
                
                # Main result card
                st.markdown("---")
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.metric(
                        "Detected Emotion",
                        result['emotion'].upper(),
                        delta=None
                    )
                
                with col2:
                    st.metric(
                        "Confidence",
                        f"{result['confidence']:.1%}"
                    )
                
                with col3:
                    color = analyzer.get_emotion_color(result['emotion'])
                    st.markdown(f"""
                    <div style='background-color: {color}; padding: 20px; border-radius: 5px; text-align: center;'>
                        <h3 style='color: white; margin: 0;'>●</h3>
                    </div>
                    """, unsafe_allow_html=True)
                
                # All emotion scores
                st.markdown("---")
                st.subheader("All Emotion Scores")
                
                scores_df = pd.DataFrame(
                    list(result['all_scores'].items()),
                    columns=['Emotion', 'Score']
                ).sort_values('Score', ascending=False)
                
                # Bar chart
                fig = ChartBuilder.create_emotion_bar_chart(
                    result['all_scores'],
                    title="Emotion Score Distribution",
                    show_percentages=False
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Scores table
                st.dataframe(
                    scores_df.style.format({'Score': '{:.2%}'}),
                    use_container_width=True,
                    hide_index=True
                )
                
            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")


def render_batch_text_analysis():
    """Render batch text analysis interface"""
    
    st.subheader("Batch Text Analysis")
    st.markdown("Enter multiple texts (one per line) for bulk analysis")
    
    # Batch text input
    batch_input = st.text_area(
        "Enter multiple texts (one per line):",
        height=200,
        placeholder="Line 1: First text\nLine 2: Second text\nLine 3: Third text...",
        key="batch_text_input"
    )
    
    col1, col2, col3 = st.columns([1, 1, 3])
    
    with col1:
        analyze_button = st.button("🔍 Analyze All", type="primary", use_container_width=True)
    
    with col2:
        clean_text = st.checkbox("Clean texts", value=True, key="batch_clean")
    
    with col3:
        remove_duplicates = st.checkbox("Remove duplicates", value=True, key="batch_dedup")
    
    if analyze_button and batch_input.strip():
        # Split into lines
        texts = [line.strip() for line in batch_input.split('\n') if line.strip()]
        
        if not texts:
            st.error("❌ No valid texts found")
            return
        
        st.info(f"📊 Found {len(texts)} texts to analyze")
        
        with st.spinner("Processing texts..."):
            try:
                # Process texts
                processed_texts = TextProcessor.process_batch(
                    texts,
                    clean=clean_text,
                    remove_duplicates=remove_duplicates,
                    filter_short=True,
                    min_length=3
                )
                
                if not processed_texts:
                    st.error("❌ No valid texts after processing")
                    return
                
                st.info(f"✅ Processing {len(processed_texts)} texts after cleaning")
                
                # Get analyzer
                analyzer = get_emotion_analyzer()
                
                # Load model if not loaded
                if not SessionStateManager.is_model_loaded():
                    with st.spinner("Loading emotion model..."):
                        analyzer.load_model()
                        SessionStateManager.set_model_loaded(True)
                
                # Progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                def update_progress(current, total):
                    progress = current / total
                    progress_bar.progress(progress)
                    status_text.text(f"Analyzing: {current}/{total}")
                
                # Analyze batch
                results = analyzer.analyze_batch(
                    processed_texts,
                    progress_callback=update_progress
                )
                
                progress_bar.empty()
                status_text.empty()
                
                # Create DataFrame
                df = BatchProcessor.create_dataframe_from_results(
                    processed_texts,
                    results,
                    metadata={'source': 'manual_batch'}
                )
                
                # Store results
                SessionStateManager.add_analysis_result('manual', {
                    'id': f"manual_batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'data': df,
                    'metadata': {
                        'total_items': len(df),
                        'source': 'manual_batch'
                    }
                })
                
                # Display results
                st.success(f"✅ Analysis complete! Processed {len(df)} texts")
                
                # Summary metrics
                st.markdown("---")
                col1, col2, col3, col4 = st.columns(4)
                
                emotion_counts = df['emotion'].value_counts()
                dominant_emotion = emotion_counts.index[0] if len(emotion_counts) > 0 else 'unknown'
                
                with col1:
                    st.metric("Total Texts", len(df))
                with col2:
                    st.metric("Dominant Emotion", dominant_emotion.upper())
                with col3:
                    st.metric("Avg Confidence", f"{df['confidence'].mean():.1%}")
                with col4:
                    st.metric("Unique Emotions", len(emotion_counts))
                
                # Visualizations
                st.markdown("---")
                col1, col2 = st.columns(2)
                
                with col1:
                    fig_bar = ChartBuilder.create_emotion_bar_chart(
                        emotion_counts.to_dict(),
                        title="Emotion Distribution"
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)
                
                with col2:
                    fig_pie = ChartBuilder.create_emotion_pie_chart(
                        emotion_counts.to_dict(),
                        title="Emotion Proportions"
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                
                # Confidence distribution
                fig_conf = ChartBuilder.create_confidence_histogram(
                    df,
                    title="Confidence Score Distribution"
                )
                st.plotly_chart(fig_conf, use_container_width=True)
                
                # Data table
                st.markdown("---")
                st.subheader("📋 Analysis Results")
                
                # Display options
                col1, col2 = st.columns([3, 1])
                with col1:
                    show_all_scores = st.checkbox("Show all emotion scores", value=False)
                with col2:
                    n_items = st.number_input("Items to display", min_value=10, max_value=len(df), value=min(50, len(df)))
                
                # Prepare display DataFrame
                display_df = df.head(n_items).copy()
                
                if not show_all_scores:
                    display_df = display_df[['text', 'emotion', 'confidence']]
                
                st.dataframe(
                    display_df.style.format({'confidence': '{:.2%}'}),
                    use_container_width=True,
                    height=400
                )
                
                # Export options
                st.markdown("---")
                st.subheader("💾 Export Results")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    csv_data = ExportUtils.to_csv(df)
                    st.download_button(
                        "📄 Download CSV",
                        csv_data,
                        file_name=ExportUtils.generate_filename("manual_analysis", "csv"),
                        mime="text/csv",
                        use_container_width=True
                    )
                
                with col2:
                    json_data = ExportUtils.to_json(df)
                    st.download_button(
                        "📋 Download JSON",
                        json_data,
                        file_name=ExportUtils.generate_filename("manual_analysis", "json"),
                        mime="application/json",
                        use_container_width=True
                    )
                
                with col3:
                    excel_data = ExportUtils.to_excel(df)
                    st.download_button(
                        "📊 Download Excel",
                        excel_data,
                        file_name=ExportUtils.generate_filename("manual_analysis", "xlsx"),
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                
            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                import traceback
                st.code(traceback.format_exc())