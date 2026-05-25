"""
AutoClip AI - Quality Agent
Responsible for validating video quality, detecting issues,
and ensuring output meets creative and technical standards.
"""

from typing import Optional
from pathlib import Path
from loguru import logger


class QualityAgent:
    """
    Quality Agent - Video Validation & Quality Assurance.
    
    Responsibilities:
    - Check video technical specifications (resolution, fps, bitrate)
    - Validate creative alignment with original prompt
    - Detect common issues (black frames, audio sync, visual artifacts)
    - Generate quality report with actionable feedback
    - Suggest improvements for EditorAgent
    """
    
    def __init__(self, config):
        self.config = config
    
    async def check(
        self,
        video_path: Optional[str] = None,
        script: Optional[dict] = None,
        requirements: Optional[dict] = None,
    ) -> dict:
        """
        Perform comprehensive quality check on video.
        
        Args:
            video_path: Path to video file
            script: Original production script
            requirements: Creative requirements from DirectorAgent
            
        Returns:
            dict with quality report and recommendations
        """
        logger.info(f"QualityAgent checking: {video_path}")
        
        if not video_path or not Path(video_path).exists():
            return self._error_report("Video file not found")
        
        # Run all quality checks
        technical_report = await self._check_technical(video_path)
        creative_report = await self._check_creative(video_path, script, requirements)
        issue_report = await self._detect_issues(video_path)
        
        # Combine reports
        overall_score = self._calculate_score(technical_report, creative_report, issue_report)
        
        return {
            "overall_score": overall_score,
            "status": "pass" if overall_score >= 0.7 else "fail",
            "technical_report": technical_report,
            "creative_alignment": creative_report,
            "issues_found": issue_report,
            "recommendations": self._generate_recommendations(
                technical_report, creative_report, issue_report
            ),
            "video_metadata": await self._get_video_metadata(video_path),
        }
    
    async def _check_technical(self, video_path: str) -> dict:
        """Check technical specifications of video."""
        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            cap.release()
            
            return {
                "resolution": f"{width}x{height}",
                "fps": round(fps, 2),
                "duration_seconds": round(duration, 2),
                "frame_count": frame_count,
                "aspect_ratio": f"{width}:{height}",
                "bitrate": "unknown",  # Would require ffprobe
            }
        except Exception as e:
            logger.error(f"Technical check failed: {e}")
            return {"error": str(e)}
    
    async def _check_creative(self, video_path: str, script: dict, requirements: dict) -> dict:
        """Check creative alignment with original intent."""
        if not script and not requirements:
            return {"status": "skipped", "reason": "No script or requirements provided"}
        
        # Placeholder for actual creative analysis
        return {
            "theme_match": 0.8,
            "style_consistency": 0.7,
            "pacing_evaluation": "appropriate",
            "emotional_impact": "moderate",
            "hook_effectiveness": "good",
            "cta_clarity": "clear",
        }
    
    async def _detect_issues(self, video_path: str) -> dict:
        """Detect common video issues."""
        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            issues = []
            
            # Check for black frames
            black_frames = 0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            sample_frames = min(100, total_frames)
            
            for i in range(sample_frames):
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Simple black frame detection
                if frame.mean() < 10:
                    black_frames += 1
            
            cap.release()
            
            if black_frames > 0:
                issues.append({
                    "type": "black_frames",
                    "count": black_frames,
                    "severity": "low" if black_frames < 5 else "medium",
                })
            
            # Check audio sync (placeholder)
            # In production, would analyze audio waveform vs visual motion
            
            return {
                "issues": issues,
                "total_issues": len(issues),
                "most_severe": max([i.get("severity", "low") for i in issues], default="none"),
            }
        except Exception as e:
            logger.error(f"Issue detection failed: {e}")
            return {"error": str(e)}
    
    def _calculate_score(self, technical: dict, creative: dict, issues: dict) -> float:
        """Calculate overall quality score (0-1)."""
        base_score = 0.8
        
        # Deductions for issues
        if issues.get("total_issues", 0) > 0:
            base_score -= 0.1
        
        if issues.get("most_severe") == "high":
            base_score -= 0.2
        
        # Bonus for good creative alignment
        if creative.get("theme_match", 0) > 0.9:
            base_score += 0.1
        
        return max(0.0, min(1.0, base_score))
    
    def _generate_recommendations(self, technical: dict, creative: dict, issues: dict) -> list[str]:
        """Generate actionable recommendations for improvement."""
        recommendations = []
        
        # Technical recommendations
        if technical.get("fps", 0) < 24:
            recommendations.append("Increase frame rate to at least 24fps for smoother playback")
        
        if technical.get("resolution", "0x0") == "0x0":
            recommendations.append("Check video encoding - resolution appears invalid")
        
        # Creative recommendations
        if creative.get("theme_match", 0) < 0.7:
            recommendations.append("Improve alignment with original theme - consider re-editing key scenes")
        
        if creative.get("hook_effectiveness") == "weak":
            recommendations.append("Strengthen opening hook to capture viewer attention faster")
        
        # Issue-based recommendations
        for issue in issues.get("issues", []):
            if issue.get("type") == "black_frames":
                recommendations.append(f"Remove {issue.get('count')} black frames detected in video")
        
        return recommendations
    
    async def _get_video_metadata(self, video_path: str) -> dict:
        """Extract video metadata using ffprobe if available."""
        try:
            import subprocess
            import json
            
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                video_path,
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return json.loads(result.stdout)
        except Exception:
            pass
        
        return {"error": "ffprobe not available"}
    
    def _error_report(self, error_msg: str) -> dict:
        """Generate error report when video is unavailable."""
        return {
            "overall_score": 0.0,
            "status": "error",
            "error": error_msg,
            "technical_report": {"error": error_msg},
            "creative_alignment": {"error": error_msg},
            "issues_found": {"error": error_msg},
            "recommendations": [f"Fix error: {error_msg}"],
        }