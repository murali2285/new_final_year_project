"""
Twitter (X) Service
Handles Twitter API v2 interactions using Tweepy
Fetches tweets from public accounts
"""

import tweepy
from tweepy.errors import TweepyException
from typing import List, Dict, Optional, Tuple
import logging
import re
from app.config import APIConfig, LimitsConfig

logger = logging.getLogger(__name__)


class TwitterService:
    """Twitter API v2 wrapper using Tweepy for fetching tweets"""
    
    def __init__(self, bearer_token: Optional[str] = None):
        """
        Initialize Twitter service
        
        Args:
            bearer_token: Twitter API v2 bearer token
        """
        self.bearer_token = bearer_token or APIConfig.TWITTER_BEARER_TOKEN
        self.client = None
        
        if self.bearer_token:
            try:
                self.client = tweepy.Client(
                    bearer_token=self.bearer_token,
                    wait_on_rate_limit=True
                )
                logger.info("Twitter service initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Twitter service: {str(e)}")
    
    def validate_connection(self) -> bool:
        """
        Validate bearer token by making a test request
        
        Returns:
            True if token is valid
        """
        if not self.client:
            return False
        
        try:
            # Test with a simple request
            self.client.get_user(username='twitter')
            return True
        except TweepyException:
            return False
    
    @staticmethod
    def extract_username(url_or_username: str) -> Optional[str]:
        """
        Extract username from Twitter URL or handle
        
        Args:
            url_or_username: Twitter URL or @username
            
        Returns:
            Username (without @) or None if invalid
        """
        # Remove @ if present
        username = url_or_username.strip().lstrip('@')
        
        # Extract from URL
        patterns = [
            r'twitter\.com/([a-zA-Z0-9_]+)',
            r'x\.com/([a-zA-Z0-9_]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, username)
            if match:
                return match.group(1)
        
        # Already a username
        if re.match(r'^[a-zA-Z0-9_]{1,15}$', username):
            return username
        
        return None
    
    def get_user_details(self, username: str) -> Optional[Dict]:
        """
        Get user profile information
        
        Args:
            username: Twitter username (without @)
            
        Returns:
            Dictionary with user details or None
        """
        if not self.client:
            raise RuntimeError("Twitter service not initialized. Check bearer token.")
        
        try:
            user = self.client.get_user(
                username=username,
                user_fields=['created_at', 'description', 'public_metrics', 'verified']
            )
            
            if not user.data:
                return None
            
            user_data = user.data
            metrics = user_data.public_metrics
            
            return {
                'id': user_data.id,
                'username': user_data.username,
                'name': user_data.name,
                'description': user_data.description or '',
                'created_at': user_data.created_at.isoformat() if user_data.created_at else None,
                'verified': user_data.verified if hasattr(user_data, 'verified') else False,
                'followers_count': metrics['followers_count'],
                'following_count': metrics['following_count'],
                'tweet_count': metrics['tweet_count']
            }
            
        except TweepyException as e:
            logger.error(f"Error fetching user details: {str(e)}")
            return None
    
    def get_user_tweets(
        self,
        username: str,
        max_results: int = None,
        exclude_replies: bool = True,
        exclude_retweets: bool = True,
        progress_callback=None
    ) -> Tuple[List[Dict], Dict]:
        """
        Fetch tweets from a user's timeline
        
        Args:
            username: Twitter username (without @)
            max_results: Maximum number of tweets
            exclude_replies: Whether to exclude replies
            exclude_retweets: Whether to exclude retweets
            progress_callback: Optional callback for progress updates
            
        Returns:
            Tuple of (tweets list, metadata dict)
        """
        if not self.client:
            raise RuntimeError("Twitter service not initialized. Check bearer token.")
        
        max_results = min(
            max_results or LimitsConfig.MAX_TWEETS_PER_ACCOUNT,
            LimitsConfig.MAX_TWEETS_PER_ACCOUNT
        )
        
        tweets = []
        
        try:
            # Get user ID first
            user_details = self.get_user_details(username)
            if not user_details:
                raise ValueError("User not found or inaccessible")
            
            user_id = user_details['id']
            
            # Build exclusions
            exclusions = []
            if exclude_replies:
                exclusions.append('replies')
            if exclude_retweets:
                exclusions.append('retweets')
            
            # Fetch tweets with pagination
            pagination_token = None
            
            while len(tweets) < max_results:
                response = self.client.get_users_tweets(
                    id=user_id,
                    max_results=min(100, max_results - len(tweets)),
                    tweet_fields=['created_at', 'public_metrics', 'lang'],
                    exclude=exclusions if exclusions else None,
                    pagination_token=pagination_token
                )
                
                if not response.data:
                    break
                
                for tweet in response.data:
                    metrics = tweet.public_metrics
                    
                    tweets.append({
                        'id': tweet.id,
                        'text': tweet.text,
                        'created_at': tweet.created_at.isoformat() if tweet.created_at else None,
                        'lang': tweet.lang if hasattr(tweet, 'lang') else 'unknown',
                        'retweet_count': metrics['retweet_count'],
                        'reply_count': metrics['reply_count'],
                        'like_count': metrics['like_count'],
                        'quote_count': metrics['quote_count']
                    })
                
                if progress_callback:
                    progress_callback(len(tweets), max_results)
                
                # Check for next page
                if hasattr(response, 'meta') and 'next_token' in response.meta:
                    pagination_token = response.meta['next_token']
                else:
                    break
            
            metadata = {
                'username': username,
                'user_id': user_id,
                'name': user_details['name'],
                'total_tweets_fetched': len(tweets),
                'followers_count': user_details['followers_count'],
                'total_tweets_available': user_details['tweet_count']
            }
            
            return tweets, metadata
            
        except TweepyException as e:
            logger.error(f"Error fetching tweets: {str(e)}")
            raise RuntimeError(f"Error fetching tweets: {str(e)}")
    
    def search_tweets(
        self,
        query: str,
        max_results: int = 100
    ) -> List[Dict]:
        """
        Search for tweets matching a query
        
        Args:
            query: Search query
            max_results: Maximum number of tweets
            
        Returns:
            List of tweet dictionaries
        """
        if not self.client:
            raise RuntimeError("Twitter service not initialized. Check bearer token.")
        
        tweets = []
        
        try:
            response = self.client.search_recent_tweets(
                query=query,
                max_results=min(100, max_results),
                tweet_fields=['created_at', 'public_metrics', 'author_id']
            )
            
            if response.data:
                for tweet in response.data:
                    metrics = tweet.public_metrics
                    
                    tweets.append({
                        'id': tweet.id,
                        'text': tweet.text,
                        'created_at': tweet.created_at.isoformat() if tweet.created_at else None,
                        'author_id': tweet.author_id,
                        'retweet_count': metrics['retweet_count'],
                        'reply_count': metrics['reply_count'],
                        'like_count': metrics['like_count']
                    })
            
            return tweets
            
        except TweepyException as e:
            logger.error(f"Error searching tweets: {str(e)}")
            raise RuntimeError(f"Error searching tweets: {str(e)}")