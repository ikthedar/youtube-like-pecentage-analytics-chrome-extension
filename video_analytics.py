import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, Any


@dataclass
class VideoMetrics:
    """Data structure representing YouTube video metrics."""
    title: str
    views: int
    likes: int
    upload_date: datetime  # Expected to be timezone-aware (UTC)


def calculate_like_percentage(views: int, likes: int) -> float:
    """Calculates the like-to-view percentage."""
    if views <= 0:
        return 0.0
    return (likes / views) * 100.0


def get_time_passed_days(upload_date: datetime, current_date: datetime | None = None) -> float:
    """Calculates how many days have passed since the video was uploaded."""
    if current_date is None:
        current_date = datetime.now(timezone.utc)
    
    # Ensure both datetimes are timezone-aware for accurate subtraction
    if upload_date.tzinfo is None:
        upload_date = upload_date.replace(tzinfo=timezone.utc)
    if current_date.tzinfo is None:
        current_date = current_date.replace(tzinfo=timezone.utc)

    delta = current_date - upload_date
    return max(delta.total_seconds() / 86400.0, 0.01)  # Minimum floor to avoid division by zero


def calculate_overall_rating(like_percentage: float, days_passed: float) -> Dict[str, Any]:
    """
    Calculates an overall reliability rating (0-100) based on the like/view percentage
    and the time elapsed since upload.
    
    Note: Newer videos naturally have a higher like-to-view ratio from core subscribers,
    whereas older videos accumulate broader, more passive views. This function applies
    a gentle logarithmic longevity boost to account for sustained engagement over time.
    """
    # Base score: A 4% to 5%+ like-to-view ratio is generally considered very strong on YouTube
    base_score = min((like_percentage / 5.0) * 75.0, 85.0)

    # Time factor: Logarithmic bonus up to 15 points for videos that maintain ratios over time
    longevity_bonus = min(math.log10(days_passed + 1) * 5.0, 15.0)

    overall_score = round(min(base_score + longevity_bonus, 100.0), 2)

    if overall_score >= 80:
        verdict = "Highly Reliable"
    elif overall_score >= 60:
        verdict = "Reliable"
    elif overall_score >= 40:
        verdict = "Average / Mixed"
    else:
        verdict = "Low Reliability"

    return {
        "overall_score": overall_score,
        "verdict": verdict
    }


def analyze_video(video: VideoMetrics) -> Dict[str, Any]:
    """Runs the full analytical pipeline on a single video."""
    like_pct = calculate_like_percentage(video.views, video.likes)
    days_passed = get_time_passed_days(video.upload_date)
    rating_info = calculate_overall_rating(like_pct, days_passed)

    return {
        "title": video.title,
        "views": video.views,
        "likes": video.likes,
        "like_to_view_percentage": round(like_pct, 2),
        "days_since_upload": round(days_passed, 1),
        "view_velocity_per_day": round(video.views / days_passed, 1),
        "overall_rating": rating_info["overall_score"],
        "reliability_verdict": rating_info["verdict"],
    }


def compare_videos(videos: list[VideoMetrics]) -> list[Dict[str, Any]]:
    """Analyzes and ranks multiple videos on the same topic by overall rating."""
    results = [analyze_video(v) for v in videos]
    return sorted(results, key=lambda x: x["overall_rating"], reverse=True)


if __name__ == "__main__":
    # Example usage comparing two videos on the same topic from different creators
    now = datetime.now(timezone.utc)
    
    video_a = VideoMetrics(
        title="Python Tutorial for Beginners - Creator A",
        views=150_000,
        likes=6_800,
        upload_date=datetime(2025, 11, 10, tzinfo=timezone.utc)
    )
    
    video_b = VideoMetrics(
        title="Learn Python Fast - Creator B",
        views=500_000,
        likes=8_500,
        upload_date=datetime(2026, 11, 25, tzinfo=timezone.utc)
    )

    ranked_videos = compare_videos([video_a, video_b])
    
    for rank, data in enumerate(ranked_videos, start=1):
        print(f"#{rank}: {data['title']}")
        print(f"   Like/View Ratio: {data['like_to_view_percentage']}%")
        print(f"   Days Passed:     {data['days_since_upload']} days")
        print(f"   View Velocity:   {data['view_velocity_per_day']} views/day")
        print(f"   Overall Rating:  {data['overall_rating']}/100 ({data['reliability_verdict']})\n")
