from __future__ import annotations
from collections import Counter
from typing import Any


def build_analytics(data: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    posts = data.get("posts", [])
    users = data.get("users", [])
    comments = data.get("comments", [])
    posts_by_user = Counter(post["userId"] for post in posts)
    comments_by_post = Counter(comment["postId"] for comment in comments)
    user_names = {user["id"]: user["name"] for user in users}
    user_activity = [
        {"user_id": user_id, "name": user_names.get(user_id, f"Unknown user {user_id}"),
         "posts": count}
        for user_id, count in posts_by_user.most_common()
    ]
    return {
        "record_counts": {"posts": len(posts), "users": len(users), "comments": len(comments)},
        "unique_post_authors": len(posts_by_user),
        "posts_per_user": dict(posts_by_user),
        "comments_per_post": dict(comments_by_post),
        "top_users": user_activity[:5],
        "user_activity": user_activity,
        "average_comments_per_post": round(len(comments) / len(posts), 2) if posts else 0.0,
    }
