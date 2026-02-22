"""
Modality Detection Engine
Identifies whether input is text, image, audio, or video
"""

from typing import Dict, Tuple
import re


class ModalityDetector:
    """
    Detects the type of input data (modality)
    Supports: Text, Image, Audio, Video
    """
    
    # File extensions for different modalities
    IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg', '.tiff', '.ico'}
    AUDIO_EXTENSIONS = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a', '.wma', '.opus'}
    VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm', '.m3u8'}
    
    # MIME types
    IMAGE_MIME_TYPES = {'image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/svg+xml'}
    AUDIO_MIME_TYPES = {'audio/mpeg', 'audio/wav', 'audio/ogg', 'audio/mp4', 'audio/flac'}
    VIDEO_MIME_TYPES = {'video/mp4', 'video/avi', 'video/quicktime', 'video/x-msvideo', 'video/webm'}
    
    @staticmethod
    def detect_from_file(file_path: str) -> str:
        """
        Detect modality from file extension
        
        Args:
            file_path: Path to the file
        
        Returns:
            "image", "audio", "video", or "text"
        """
        ext = '.' + file_path.split('.')[-1].lower()
        
        if ext in ModalityDetector.IMAGE_EXTENSIONS:
            return "image"
        elif ext in ModalityDetector.AUDIO_EXTENSIONS:
            return "audio"
        elif ext in ModalityDetector.VIDEO_EXTENSIONS:
            return "video"
        else:
            return "text"
    
    @staticmethod
    def detect_from_mime_type(mime_type: str) -> str:
        """
        Detect modality from MIME type
        
        Args:
            mime_type: MIME type string (e.g., "image/png")
        
        Returns:
            "image", "audio", "video", or "text"
        """
        mime_type = mime_type.lower()
        
        if any(m in mime_type for m in ModalityDetector.IMAGE_MIME_TYPES):
            return "image"
        elif any(m in mime_type for m in ModalityDetector.AUDIO_MIME_TYPES):
            return "audio"
        elif any(m in mime_type for m in ModalityDetector.VIDEO_MIME_TYPES):
            return "video"
        else:
            return "text"
    
    @staticmethod
    def detect_from_base64(base64_string: str, mime_type: str = None) -> str:
        """
        Detect modality from base64 encoded data
        
        Args:
            base64_string: Base64 encoded data
            mime_type: Optional MIME type hint
        
        Returns:
            "image", "audio", "video", or "text"
        """
        if mime_type:
            return ModalityDetector.detect_from_mime_type(mime_type)
        
        # Try to detect from base64 string patterns
        # This is a simple heuristic; actual detection would require decoding
        
        # Common base64 prefixes:
        # Images: /9j/ (JPEG), iVB (PNG)
        # Audio: //N (MP3), RIFF (WAV)
        # Video: AAAAIG (MP4), RIFF (AVI)
        
        if base64_string.startswith(('/9j/', 'iVB')):
            return "image"
        elif base64_string.startswith(('//N', 'RIFF')):
            return "audio"
        elif base64_string.startswith(('AAAAIG', 'RIFF')):
            return "video"
        else:
            return "text"
    
    @staticmethod
    def detect_from_url(url: str) -> str:
        """
        Detect modality from URL
        
        Args:
            url: URL string
        
        Returns:
            "image", "audio", "video", or "text"
        """
        url = url.lower()
        
        image_patterns = ['.jpg', '.jpeg', '.png', '.gif', '.webp', 'image']
        audio_patterns = ['.mp3', '.wav', '.flac', '.ogg', 'audio']
        video_patterns = ['.mp4', '.avi', '.mov', '.mkv', 'video', 'youtube', 'vimeo']
        
        if any(pattern in url for pattern in image_patterns):
            return "image"
        elif any(pattern in url for pattern in audio_patterns):
            return "audio"
        elif any(pattern in url for pattern in video_patterns):
            return "video"
        else:
            return "text"
    
    @staticmethod
    def analyze_text_content(text: str) -> Dict[str, any]:
        """
        Analyze text content to extract metadata
        Useful for estimating processing requirements
        
        Args:
            text: Text content to analyze
        
        Returns:
            {
                "char_count": int,
                "word_count": int,
                "line_count": int,
                "estimated_tokens": int,
                "language": str,
                "content_type": str,
            }
        """
        char_count = len(text)
        word_count = len(text.split())
        line_count = text.count('\n') + 1
        
        # Rough token estimation: 1 token ≈ 4 characters
        estimated_tokens = max(1, char_count // 4)
        
        # Simple language detection (just for demo)
        # In production, use TextBlob or langdetect
        language = "english"
        if hasattr(text, '__contains__'):
            if any(char in text for char in ['।', 'ा', 'े']):  # Hindi script
                language = "hindi"
            elif any(char in text for char in ['中', '国']):  # Chinese characters
                language = "chinese"
        
        # Detect content type
        content_type = "general"
        if re.search(r'<[^>]+>', text):
            content_type = "html"
        elif text.strip().startswith('{') or text.strip().startswith('['):
            content_type = "json"
        elif "```" in text:
            content_type = "code_block"
        
        return {
            "char_count": char_count,
            "word_count": word_count,
            "line_count": line_count,
            "estimated_tokens": estimated_tokens,
            "language": language,
            "content_type": content_type,
        }


# Initialize global modality detector
modality_detector = ModalityDetector()
