"""
Reddit Service
Handles Reddit API interactions using PRAW
Fetches post comments from public subreddits
"""

import praw
from praw.exceptions import PRAWException
from typing import List, Dict, Optional, Tuple
import logging
import re
from app.config import APIConfig, LimitsConfig

logger = logging.getLogger(__name__)


class RedditService:
    """Reddit API wrapper using PRAW for fetching comments"""
    
    def __init__(
        self, 
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """
        Initialize Reddit service
        
        Args:
            client_id: Reddit app client ID
            client_secret: Reddit app client secret
            user_agent: User agent string
        """
        self.client_id = client_id or APIConfig.REDDIT_CLIENT_ID
        self.client_secret = client_secret or APIConfig.REDDIT_CLIENT_SECRET
        self.user_agent = user_agent or APIConfig.REDDIT_USER_AGENT
        self.reddit = None
        
        if self.client_id and self.client_secret:
            try:
                self.reddit = praw.Reddit(
                    client_id=self.client_id,
                    client_secret=self.client_secret,
                    user_agent=self.user_agent
                )
                self.reddit.read_only = True  # Only read public data
                logger.info("Reddit service initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Reddit service: {str(e)}")
    
    def validate_connection(self) -> bool:
        """
        Validate API credentials by making a test request
        
        Returns:
            True if credentials are valid
        """
        if not self.reddit:
            return False
        
        try:
            # Test with a simple request
            _ = self.reddit.user.me()
            return True
        except Exception:
            # For read-only access, this will fail but connection is still valid
            try:
                _ = list(self.reddit.subreddit('python').hot(limit=1))
                return True
            except Exception:
                return False
    
    @staticmethod
    def extract_post_id(url_or_id: str) -> Optional[str]:
        """
        Extract post ID from Reddit URL
        
        Args:
            url_or_id: Reddit URL or post ID
            
        Returns:
            Post ID or None if invalid
        """
        # Already a post ID (6-7 alphanumeric characters)
        if len(url_or_id) in [6, 7] and url_or_id.isalnum():
            return url_or_id
        
        # Extract from URL
        patterns = [
            r'reddit\.com/r/\w+/comments/([a-zA-Z0-9]{6,7})',
            r'redd\.it/([a-zA-Z0-9]{6,7})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url_or_id)
            if match:
                return match.group(1)
        
        return None
    
    def get_post_details(self, post_id: str) -> Optional[Dict]:
        """
        Get post metadata
        
        Args:
            post_id: Reddit post ID
            
        Returns:
            Dictionary with post details or None
        """
        if not self.reddit:
            raise RuntimeError("Reddit service not initialized. Check credentials.")
        
        try:
            submission = self.reddit.submission(id=post_id)
            
            return {
                'id': post_id,
                'title': submission.title,
                'subreddit': submission.subreddit.display_name,
                'author': str(submission.author) if submission.author else '[deleted]',
                'score': submission.score,
                'num_comments': submission.num_comments,
                'created_utc': submission.created_utc,
                'url': submission.url,
                'selftext': submission.selftext
            }
            
        except PRAWException as e:
            logger.error(f"Error fetching post details: {str(e)}")
            return None
    
    def get_post_comments(
        self,
        post_id: str,
        max_results: int = None,
        progress_callback=None
    ) -> Tuple[List[Dict], Dict]:
        """
        Fetch comments from a Reddit post
        
        Args:
            post_id: Reddit post ID
            max_results: Maximum number of comments
            progress_callback: Optional callback for progress updates
            
        Returns:
            Tuple of (comments list, metadata dict)
        """
        if not self.reddit:
            raise RuntimeError("Reddit service not initialized. Check credentials.")
        
        max_results = max_results or LimitsConfig.MAX_COMMENTS_PER_POST
        comments = []
        
        try:
            submission = self.reddit.submission(id=post_id)
            post_details = self.get_post_details(post_id)
            
            if not post_details:
                raise ValueError("Post not found or inaccessible")
            
            # Expand all comment trees
            submission.comments.replace_more(limit=None)
            
            # Flatten comment tree
            all_comments = submission.comments.list()
            
            for i, comment in enumerate(all_comments):
                if len(comments) >= max_results:
                    break
                
                # Skip deleted/removed comments
                if comment.body in ['[deleted]', '[removed]']:
                    continue
                
                comments.append({
                    'id': comment.id,
                    'text': comment.body,
                    'author': str(comment.author) if comment.author else '[deleted]',
                    'score': comment.score,
                    'created_utc': comment.created_utc
                })
                
                if progress_callback and i % 10 == 0:
                    progress_callback(len(comments), max_results)
            
            metadata = {
                'post_id': post_id,
                'post_title': post_details['title'],
                'subreddit': post_details['subreddit'],
                'total_comments_fetched': len(comments),
                'total_comments_available': post_details['num_comments']
            }
            
            return comments, metadata
            
        except PRAWException as e:
            logger.error(f"Error fetching comments: {str(e)}")
            raise RuntimeError(f"Error fetching comments: {str(e)}")
    
    def get_subreddit_posts(
        self,
        subreddit_name: str,
        limit: int = 10,
        sort_by: str = 'hot'
    ) -> List[Dict]:
        """
        Get posts from a subreddit
        
        Args:
            subreddit_name: Name of subreddit
            limit: Number of posts to fetch
            sort_by: Sort method ('hot', 'new', 'top', 'rising')
            
        Returns:
            List of post dictionaries
        """
        if not self.reddit:
            raise RuntimeError("Reddit service not initialized. Check credentials.")
        
        posts = []
        
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            
            # Get posts based on sort method
            if sort_by == 'hot':
                submissions = subreddit.hot(limit=limit)
            elif sort_by == 'new':
                submissions = subreddit.new(limit=limit)
            elif sort_by == 'top':
                submissions = subreddit.top(limit=limit)
            elif sort_by == 'rising':
                submissions = subreddit.rising(limit=limit)
            else:
                submissions = subreddit.hot(limit=limit)
            
            for submission in submissions:
                posts.append({
                    'id': submission.id,
                    'title': submission.title,
                    'author': str(submission.author) if submission.author else '[deleted]',
                    'score': submission.score,
                    'num_comments': submission.num_comments,
                    'created_utc': submission.created_utc,
                    'url': submission.url
                })
            
            return posts
            
        except PRAWException as e:
            logger.error(f"Error fetching subreddit posts: {str(e)}")
            raise RuntimeError(f"Error fetching subreddit posts: {str(e)}")