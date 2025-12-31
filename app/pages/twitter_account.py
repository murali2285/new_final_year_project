"""
Twitter Account Analysis Page
Analyzes emotions in tweets from a public Twitter/X account
"""

import streamlit as st
import pandas as pd
from app.services.twitter_service import TwitterService
from app.services.emotion_analyzer import get_emotion_analyzer
from app.utils.text_processor import TextProcessor
from app.utils.batch_processor import BatchProcessor
from app.utils.chart_builder import ChartBuilder
from app.utils.export_utils import ExportUtils
from app.session_state import SessionStateManager
from app.config import APIConfig, LimitsConfig
from datetime import datetime


def render():
    """Render Twitter account analysis page"""
    
    st.title("🐦 Twitter Account Analysis")
    st.markdown("Analyze emotions in tweets from a public Twitter/X account")
    
    # Check API key
    if not APIConfig.TWITTER_BEARER_TOKEN:
        st.error("❌ Twitter API bearer token not configured. Please add it to your .env file.")
        st.info("Get your token from [Twitter Developer Portal](https://developer.twitter.com/)")
        return
    
    # Initialize service
    twitter_service = TwitterService()
    
    if not twitter_service.validate_connection():
        st.error("❌ Failed to connect to Twitter API. Check your bearer token.")
        return
    else:
        SessionStateManager.set_api_status('twitter', True)
    
    # Input section
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        account_input = st.text_input(
            "Twitter Username or URL:",
            placeholder="@username or https://twitter.com/username",
            key="twitter_account_input"
        )
    
    with col2:
        max_tweets = st.number_input(
            "Max tweets:",
            min_value=10,
            max_value=min(500, LimitsConfig.MAX_TWEETS_PER_ACCOUNT),
            value=100,
            step=10
        )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        exclude_replies = st.checkbox("Exclude replies", value=True)
    with col2:
        exclude_retweets = st.checkbox("Exclude retweets", value=True)
    with col3:
        clean_text = st.checkbox("Clean tweets", value=True)
    
    analyze_button = st.button("🔍 Analyze Account", type="primary", use_container_width=True)
    
    if analyze_button and account_input.strip():
        username = TwitterService.extract_username(account_input)
        
        if not username:
            st.error("❌ Invalid Twitter username or URL")
            return
        
        with st.spinner("Fetching account details..."):
            try:
                user_details = twitter_service.get_user_details(username)
                
                if not user_details:
                    st.error("❌ Account not found or inaccessible")
                    return
                
                st.success("✅ Account found!")
                
                with st.expander("👤 Account Information", expanded=True):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Name:** {user_details['name']}")
                        st.markdown(f"**Username:** @{user_details['username']}")
                        st.markdown(f"**Bio:** {user_details['description'][:100]}...")
                    with col2:
                        st.markdown(f"**Followers:** {user_details['followers_count']:,}")
                        st.markdown(f"**Following:** {user_details['following_count']:,}")
                        st.markdown(f"**Total Tweets:** {user_details['tweet_count']:,}")
                
                # Fetch tweets
                st.markdown("---")
                with st.spinner(f"Fetching up to {max_tweets} tweets..."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    def fetch_progress(current, total):
                        progress_bar.progress(min(current / total, 1.0))
                        status_text.text(f"Fetching: {current}/{total}")
                    
                    tweets, metadata = twitter_service.get_user_tweets(
                        username,
                        max_results=max_tweets,
                        exclude_replies=exclude_replies,
                        exclude_retweets=exclude_retweets,
                        progress_callback=fetch_progress
                    )
                    
                    progress_bar.empty()
                    status_text.empty()
                
                if not tweets:
                    st.warning("⚠️ No tweets found")
                    return
                
                st.success(f"✅ Fetched {len(tweets)} tweets")
                
                # Process tweets
                tweet_texts = [t['text'] for t in tweets]
                
                processed_texts = TextProcessor.process_batch(
                    tweet_texts,
                    clean=clean_text,
                    remove_duplicates=False,  # Keep all tweets
                    filter_short=True
                )
                
                if not processed_texts:
                    st.error("❌ No valid tweets after processing")
                    return
                
                # Analyze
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
                        'username': username,
                        'account_name': user_details['name']
                    }
                )
                
                # Store results
                SessionStateManager.add_analysis_result('twitter', {
                    'id': f"twitter_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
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
                    st.metric("Tweets Analyzed", len(df))
                with col2:
                    st.metric("Dominant Emotion", dominant.upper())
                with col3:
                    st.metric("Avg Confidence", f"{df['confidence'].mean():.1%}")
                with col4:
                    st.metric("Unique Emotions", len(emotion_counts))
                
                # Visualizations
                st.markdown("---")
                st.subheader("📊 Tweet Emotion Analysis")
                
                tab1, tab2 = st.tabs(["Distribution", "Details"])
                
                with tab1:
                    col1, col2 = st.columns(2)
                    with col1:
                        fig_bar = ChartBuilder.create_emotion_bar_chart(
                            emotion_counts.to_dict(),
                            title=f"@{username}'s Tweet Emotions"
                        )
                        st.plotly_chart(fig_bar, use_container_width=True)
                    with col2:
                        fig_pie = ChartBuilder.create_emotion_pie_chart(
                            emotion_counts.to_dict(),
                            title="Emotion Proportions"
                        )
                        st.plotly_chart(fig_pie, use_container_width=True)
                    
                    fig_conf = ChartBuilder.create_confidence_histogram(df)
                    st.plotly_chart(fig_conf, use_container_width=True)
                
                with tab2:
                    # Show top tweets by emotion
                    for emotion in emotion_counts.index[:3]:
                        with st.expander(f"{emotion.upper()} - {emotion_counts[emotion]} tweets"):
                            emotion_tweets = df[df['emotion'] == emotion].head(5)
                            for _, row in emotion_tweets.iterrows():
                                st.markdown(f"- *{row['text'][:150]}...* `({row['confidence']:.1%})`")
                    
                    # Full data
                    st.markdown("---")
                    st.dataframe(
                        df[['text', 'emotion', 'confidence']].style.format({'confidence': '{:.2%}'}),
                        use_container_width=True,
                        height=400
                    )
                
                # Export
                st.markdown("---")
                st.subheader("💾 Export Results")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.download_button("📄 CSV", ExportUtils.to_csv(df),
                        file_name=ExportUtils.generate_filename(f"twitter_{username}", "csv"),
                        mime="text/csv", use_container_width=True)
                with col2:
                    st.download_button("📋 JSON", ExportUtils.to_json(df),
                        file_name=ExportUtils.generate_filename(f"twitter_{username}", "json"),
                        mime="application/json", use_container_width=True)
                with col3:
                    st.download_button("📊 Excel", ExportUtils.to_excel(df),
                        file_name=ExportUtils.generate_filename(f"twitter_{username}", "xlsx"),
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True)
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")